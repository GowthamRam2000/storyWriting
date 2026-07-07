import { Suspense } from "react";
import LoginForm from "@/components/auth/LoginForm";
import { AuthCard } from "@/components/auth/AuthCard";

export const metadata = { title: "Sign In" };

export default async function LoginPage(props: {
  searchParams?: Promise<{ redirect?: string }>;
}) {
  const searchParams = await props.searchParams;
  const redirect = searchParams?.redirect || "";
  const registerHref = redirect
    ? `/auth/register/?redirect=${encodeURIComponent(redirect)}`
    : "/auth/register/";

  return (
    <main className="flex-1 flex items-center justify-center bg-gradient-to-b from-[#FFF3E0] via-[#FFE9A3] to-[#FFE0F0] px-4 py-12">
      <div className="w-full max-w-md">
        <AuthCard
          title="Welcome back"
          subtitle="Continue your journey through Indian history."
          delay={0.1}
          pose="wave"
        >
          <Suspense fallback={<div className="h-40 flex items-center justify-center"><p className="text-ink-soft text-sm font-baloo">Loading...</p></div>}>
            <LoginForm />
          </Suspense>
        </AuthCard>
        <p className="mt-6 text-sm text-center text-ink-soft font-baloo">
          Don&apos;t have an account?{" "}
          <a href={registerHref} className="text-saffron font-bold hover:underline">
            Create one
          </a>
        </p>
      </div>
    </main>
  );
}