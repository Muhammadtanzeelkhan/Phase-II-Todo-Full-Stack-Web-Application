"use client";

import { AuthForm } from "@/components/auth-form";
import { useRouter } from "next/navigation";
import { toast } from "sonner";
import Link from "next/link";

export default function SignupPage() {
  const router = useRouter();

  const handleSignup = async (data: {
    name: string;
    email: string;
    password: string;
  }) => {
    try {
      // TODO: Implement Better Auth signup
      // For now, simulate signup
      console.log("Signup data:", data);

      // Simulate API call
      await new Promise((resolve) => setTimeout(resolve, 1000));

      // Store token (temporary - will be replaced with Better Auth)
      localStorage.setItem("auth_token", "dummy_token");

      toast.success("Account created successfully!");
      router.push("/tasks");
    } catch (error: any) {
      toast.error(error.message || "Failed to create account");
      throw error;
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-background px-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-foreground mb-2">
            Create an account
          </h1>
          <p className="text-muted-foreground">
            Get started with your todo list today
          </p>
        </div>

        <div className="bg-card border border-border rounded-lg p-6 shadow-sm">
          <AuthForm mode="signup" onSubmit={handleSignup} />

          <div className="mt-6 text-center">
            <p className="text-sm text-muted-foreground">
              Already have an account?{" "}
              <Link
                href="/login"
                className="text-primary hover:underline font-medium"
              >
                Sign in
              </Link>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}