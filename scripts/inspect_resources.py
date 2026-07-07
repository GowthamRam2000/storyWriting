"""Inspect all external resources and APIs for the Story Book project."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

import httpx


def load_env() -> dict[str, str]:
    """Load .env file manually (before pydantic-settings)."""
    env_path = Path(__file__).resolve().parents[1] / ".env"
    env: dict[str, str] = {}
    if not env_path.exists():
        print(f"❌ .env not found at {env_path}")
        return env
    with env_path.open() as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            env[key] = value.strip().strip('"').strip("'")
    return env


def check_ollama_cloud_models(env: dict[str, str]) -> dict[str, object]:
    """List available models on Ollama Cloud."""
    key = env.get("OLLAMA_CLOUD_API_KEY", "")
    base = env.get("OLLAMA_CLOUD_BASE_URL", "https://api.ollama.com/v1")
    if not key:
        return {"status": "missing_key"}
    try:
        r = httpx.get(f"{base}/models", headers={"Authorization": f"Bearer {key}"}, timeout=15, follow_redirects=True)
        if r.status_code != 200:
            return {"status": "error", "code": r.status_code, "body": r.text[:200]}
        data = r.json()
        models = [m["id"] for m in data.get("data", [])]
        return {"status": "ok", "models": models}
    except Exception as e:
        return {"status": "exception", "error": str(e)}


def check_ollama_inference(env: dict[str, str]) -> dict[str, object]:
    """Test a minimal inference call on Ollama Cloud."""
    key = env.get("OLLAMA_CLOUD_API_KEY", "")
    base = env.get("OLLAMA_CLOUD_BASE_URL", "https://api.ollama.com/v1")
    if not key:
        return {"status": "missing_key"}
    model = env.get("OLLAMA_SMOKE_MODEL") or "qwen3.5:397b-cloud"
    try:
        r = httpx.post(
            f"{base}/chat/completions",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json={"model": model, "messages": [{"role": "user", "content": "hi"}], "max_tokens": 5},
            timeout=30,
            follow_redirects=True,
        )
        if r.status_code == 200:
            return {"status": "ok"}
        return {"status": "error", "code": r.status_code, "body": r.text[:300]}
    except Exception as e:
        return {"status": "exception", "error": str(e)}


async def check_gemini_vertex(env: dict[str, str]) -> dict[str, object]:
    """Test Google Gemini through the configured app client."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
    try:
        from app.config import get_settings
        from app.services.gemini_client import GeminiClient

        settings = get_settings()
        text = await GeminiClient(settings).generate(
            model=settings.gemini_text_model,
            system_prompt="Return exactly the requested short text.",
            user_prompt="Return exactly: VERTEX_OK",
            temperature=0.0,
            max_tokens=128,
            response_mime_type="text/plain",
            thinking_budget=0,
        )
        return {
            "status": "ok" if text.strip() == "VERTEX_OK" else "unexpected_response",
            "model": settings.gemini_text_model,
            "project": settings.gemini_vertex_project_id or settings.firebase_project_id,
            "location": settings.gemini_vertex_location,
            "response": text.strip(),
        }
    except Exception as e:
        return {"status": "exception", "error": str(e)}


def check_openrouter(env: dict[str, str]) -> dict[str, object]:
    """Test OpenRouter API."""
    key = env.get("OPENROUTER_API_KEY", "")
    if not key:
        return {"status": "missing_key"}
    try:
        r = httpx.get(
            "https://openrouter.ai/api/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=15,
        )
        if r.status_code != 200:
            return {"status": "error", "code": r.status_code, "body": r.text[:200]}
        data = r.json()
        models = [m["id"] for m in data.get("data", [])]
        return {"status": "ok", "model_count": len(models)}
    except Exception as e:
        return {"status": "exception", "error": str(e)}


def check_firebase_admin(env: dict[str, str]) -> dict[str, object]:
    """Check Firebase Admin SDK credentials file exists."""
    path = env.get("GOOGLE_APPLICATION_CREDENTIALS", "")
    if not path:
        return {"status": "missing_path"}
    p = Path(path)
    if not p.exists():
        return {"status": "missing_file", "path": str(p)}
    try:
        with p.open() as f:
            data = json.load(f)
        project_id = data.get("project_id", "unknown")
        return {"status": "ok", "path": str(p), "project_id": project_id}
    except Exception as e:
        return {"status": "invalid_json", "path": str(p), "error": str(e)}


def validate_model_configs(available: list[str]) -> list[dict[str, str]]:
    """Check if fallback Ollama models exist in Ollama Cloud."""
    from app.config import get_settings
    s = get_settings()
    configs = [
        ("story_writer_model", s.story_writer_model),
        ("page_writer_model", s.page_writer_model),
        ("flash_model", s.flash_model),
        ("qa_model", s.qa_model),
    ]
    results = []
    for name, model in configs:
        if model.startswith("gemini-"):
            results.append({"name": name, "configured": model, "exists": True, "provider": "vertex"})
        else:
            exists = model in available
            results.append({"name": name, "configured": model, "exists": exists, "provider": "ollama"})
    return results


def main() -> int:
    env = load_env()
    if not env:
        print("\nAborting: .env is missing or empty.")
        return 1

    print("=" * 70)
    print(" Indian Empires Story Book — Resource Inspector ")
    print("=" * 70)

    # 1. Ollama Cloud — Models List
    print("\n1️⃣  Ollama Cloud — Model Listing")
    ollama = check_ollama_cloud_models(env)
    if ollama["status"] == "ok":
        models = ollama["models"]
        print(f"   ✅ API key valid — {len(models)} models available")
        relevant = [m for m in models if any(x in m.lower() for x in ["deepseek-v4", "qwen3.5", "gemma4", "kimi", "nemotron-3-super"])]
        print(f"   Relevant models: {', '.join(relevant)}")
    else:
        print(f"   ❌ {ollama['status']}: {ollama.get('code', ollama.get('error', 'unknown'))}")

    # 2. Ollama Cloud — Inference
    print("\n2️⃣  Ollama Cloud — Inference (Chat Completions)")
    inf = check_ollama_inference(env)
    if inf["status"] == "ok":
        print("   ✅ Inference endpoint works")
    elif inf["status"] == "error":
        print(f"   ⚠️  Inference blocked: HTTP {inf['code']} — {inf['body']}")
        print("   → Likely cause: API key valid for listing but inference requires billing/credits")
    else:
        print(f"   ❌ {inf['status']}: {inf.get('error', 'unknown')}")

    # 3. Gemini Vertex AI
    print("\n3️⃣  Google Gemini / Vertex AI")
    gemini = asyncio.run(check_gemini_vertex(env))
    if gemini["status"] == "ok":
        print(f"   ✅ Vertex call worked — {gemini['model']} in {gemini['location']}")
        print(f"   Project: {gemini['project']}")
    elif gemini["status"] == "unexpected_response":
        print(f"   ⚠️  Vertex call returned unexpected text: {gemini.get('response', '')!r}")
    else:
        print(f"   ❌ {gemini['status']}: {gemini.get('code', gemini.get('error', 'unknown'))}")

    # 4. OpenRouter
    print("\n4️⃣  OpenRouter (Fallback)")
    or_data = check_openrouter(env)
    if or_data["status"] == "ok":
        print(f"   ✅ API key valid — {or_data['model_count']} models available")
    else:
        print(f"   ❌ {or_data['status']}: {or_data.get('code', or_data.get('error', 'unknown'))}")

    # 5. Firebase Admin SDK
    print("\n5️⃣  Firebase Admin SDK")
    fb = check_firebase_admin(env)
    if fb["status"] == "ok":
        print("   ✅ Credentials file exists")
        print(f"   Path: {fb['path']}")
        print(f"   Project: {fb['project_id']}")
    else:
        print(f"   ❌ {fb['status']}: {fb.get('path', fb.get('error', 'unknown'))}")

    # 6. Model Config Validation
    print("\n6️⃣  Model Configuration Validation")
    if ollama["status"] == "ok":
        available = ollama["models"]
        # Need to be in backend dir for import
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
        try:
            results = validate_model_configs(available)
            for r in results:
                icon = "✅" if r["exists"] else "❌"
                print(f"   {icon} {r['name']:25s} → {r['configured']} ({r['provider']})")
        except Exception as e:
            print(f"   ⚠️  Could not validate configs: {e}")
    else:
        print("   ⚠️  Skipped (Ollama Cloud unreachable)")

    print("\n" + "=" * 70)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
