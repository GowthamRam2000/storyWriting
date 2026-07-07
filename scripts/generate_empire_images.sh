#!/bin/bash
# Generate empire card images using MiniMax image-01
# Run after: mmx auth login --api-key YOUR_KEY

set -e

OUT_DIR="/Users/gowthamram/PycharmProjects/story/frontend/public/images/empires"
mkdir -p "$OUT_DIR"

echo "Generating Chola Empire image..."
mmx image generate \
  --prompt "Ancient South Indian Chola temple by the ocean at sunset, grand bronze Nataraja statue silhouette, Tamil architecture with ornate gopuram tower, sailing ships on the horizon, warm saffron and gold tones, painterly digital illustration, cinematic wide shot" \
  --aspect-ratio 16:9 \
  --out-dir "$OUT_DIR" \
  --out-prefix chola-empire \
  --quiet

echo "Generating Maurya Empire image..."
mmx image generate \
  --prompt "Ancient Mauryan empire palace courtyard in Pataliputra, polished sandstone Ashoka pillar with four lion capital, Buddhist stupas in background, lush gardens, warm earthy red and gold tones, classical Indian architectural illustration, wide panoramic view" \
  --aspect-ratio 16:9 \
  --out-dir "$OUT_DIR" \
  --out-prefix maurya-empire \
  --quiet

echo "Generating Gupta Empire image..."
mmx image generate \
  --prompt "Golden Age Gupta empire court scene, scholars with palm leaf manuscripts, astronomer observing stars, ornate temple architecture, flying Apsaras sculptures, rich golden and deep blue tones, classical Indian miniature painting style, wide composition" \
  --aspect-ratio 16:9 \
  --out-dir "$OUT_DIR" \
  --out-prefix gupta-empire \
  --quiet

echo "Generating Mughal Empire image..."
mmx image generate \
  --prompt "Grand Mughal empire garden palace, white marble pavilion with onion domes reflecting in a lotus pool, cypress trees, intricate jaali screens, soft twilight purple and gold sky, painterly illustration, wide cinematic composition" \
  --aspect-ratio 16:9 \
  --out-dir "$OUT_DIR" \
  --out-prefix mughal-empire \
  --quiet

echo "Generating Vijayanagara Empire image..."
mmx image generate \
  --prompt "Magnificent Vijayanagara empire stone temple complex at Hampi, massive granite gopuram towers, stone chariot in courtyard, banana plantations, boulder-strewn landscape, warm sunset orange and stone grey tones, Indian architectural illustration, wide view" \
  --aspect-ratio 16:9 \
  --out-dir "$OUT_DIR" \
  --out-prefix vijayanagara-empire \
  --quiet

echo "Generating Maratha Empire image..."
mmx image generate \
  --prompt "Mighty Maratha hill fort at Sahyadri mountains, imposing stone walls on cliff edge, triangular orange Maratha banner, dense monsoon green valleys below, dramatic clouds, rich green and saffron tones, painterly historical illustration, wide cinematic shot" \
  --aspect-ratio 16:9 \
  --out-dir "$OUT_DIR" \
  --out-prefix maratha-empire \
  --quiet

echo "Generating Sikh Empire image..."
mmx image generate \
  --prompt "Sikh empire golden fortress and city of Lahore, Nishan Sahib flag with Khanda symbol, white marble buildings, Punjabi mustard fields in foreground, clear blue sky, royal blue and gold tones, painterly historical illustration, wide panoramic composition" \
  --aspect-ratio 16:9 \
  --out-dir "$OUT_DIR" \
  --out-prefix sikh-empire \
  --quiet

echo "Generating Pallava Empire image..."
mmx image generate \
  --prompt "Ancient Pallava Shore Temple at Mahabalipuram, granite rock-cut architecture on Bay of Bengal coast, Shore Temple silhouetted against crashing waves and sunrise, fishing boats, seagulls, warm coral and ocean blue tones, painterly Indian temple illustration, wide view" \
  --aspect-ratio 16:9 \
  --out-dir "$OUT_DIR" \
  --out-prefix pallava-empire \
  --quiet

echo ""
echo "All empire images generated in: $OUT_DIR"
echo "They are saved as .jpg files — rename to exactly match the empire IDs if needed."
