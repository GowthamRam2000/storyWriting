import { Suspense } from "react";
import Link from "next/link";
import RegisterForm from "@/components/auth/RegisterForm";
import { Said } from "@/components/ui/Said";
import { AuthCard } from "@/components/auth/AuthCard";
import { LeafLoader } from "@/components/ui/LeafLoader";
import { buttonVariants } from "@/components/ui/button";

export const metadata = { title: "Create account" };

export default async function RegisterPage(props: {
  searchParams?: Promise<{ redirect?: string }>;
}) {
  const searchParams = await props.searchParams;
  const redirect = searchParams?.redirect || "";
  const loginHref = redirect
    ? `/auth/login/?redirect=${encodeURIComponent(redirect)}`
    : "/auth/login/";

  return (
    <AuthCard
      title="Create an account"
      subtitle="Reading never needs one. An account lets you ask the owl about a story."
      empireId="chola-empire"
      objectPosition="35% 50%"
      line="Bronze, stone and sea: the Chola stories start here."
      footer={
        <p>
          <Said>Already have an account?</Said>{" "}
          <Link href={loginHref} className={buttonVariants({ variant: "link" })}>
            <Said>Sign in</Said>
          </Link>
        </p>
      }
    >
      <Suspense fallback={<LeafLoader label="Loading the form" />}>
        <RegisterForm />
      </Suspense>
    </AuthCard>
  );
}
