import { Suspense } from "react";
import Link from "next/link";
import LoginForm from "@/components/auth/LoginForm";
import { Said } from "@/components/ui/Said";
import { AuthCard } from "@/components/auth/AuthCard";
import { LeafLoader } from "@/components/ui/LeafLoader";
import { buttonVariants } from "@/components/ui/button";

export const metadata = { title: "Sign in" };

export default async function LoginPage(props: {
  searchParams?: Promise<{ redirect?: string }>;
}) {
  const searchParams = await props.searchParams;
  const redirect = searchParams?.redirect || "";
  const registerHref = redirect
    ? `/auth/register/?redirect=${encodeURIComponent(redirect)}`
    : "/auth/register/";

  return (
    <AuthCard
      title="Sign in"
      subtitle="For readers who ask the owl questions. Every story is open without signing in."
      empireId="vijayanagara-empire"
      line="Two and a half thousand years of stories, waiting where you left off."
      footer={
        <p>
          <Said>New here?</Said>{" "}
          <Link href={registerHref} className={buttonVariants({ variant: "link" })}>
            <Said>Create an account</Said>
          </Link>
        </p>
      }
    >
      <Suspense fallback={<LeafLoader label="Loading sign-in" />}>
        <LoginForm />
      </Suspense>
    </AuthCard>
  );
}
