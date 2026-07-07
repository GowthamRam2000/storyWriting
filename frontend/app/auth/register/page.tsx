import { Suspense } from "react";
import RegisterForm from "@/components/auth/RegisterForm";
import { AuthCard } from "@/components/auth/AuthCard";

export const metadata = { title: "Create Account" };

export default async function RegisterPage(props: {
  searchParams?: Promise<{ redirect?: string }>;
}) {
  const searchParams = await props.searchParams;
  const redirect = searchParams?.redirect || "";
  const loginHref = redirect
    ? `/auth/login/?redirect=${encodeURIComponent(redirect)}`
    : "/auth/login/";

  return (
    <main className="flex-1 flex items-center justify-center bg-gradient-to-b from-[#FFF3E0] via-[#FFE9A3] to-[#FFE0F0] px-4 py-12">
      <div className="w-full max-w-md">
        <AuthCard
          title="Join the story"
          subtitle="Free forever. No spam, ever."
          delay={0.1}
          pose="wave"
        >
          <Suspense fallback={<div className="h-40 flex items-center justify-center"><p className="text-ink-soft text-sm font-baloo">Loading...</p></div>}>
            <RegisterForm />
          </Suspense>
        </AuthCard>
        <p className="mt-6 text-sm text-center text-ink-soft font-baloo">
          Already have an account?{" "}
          <a href={loginHref} className="text-saffron font-bold hover:underline">
            Sign in
          </a>
        </p>
      </div>
    </main>
  );
}