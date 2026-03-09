"use client";

import { useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { motion } from "framer-motion";
import { CheckCircle2, Loader2, XCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { verifyCheckoutSession } from "@/lib/stripe";

export default function PaymentSuccessPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [status, setStatus] = useState<"loading" | "success" | "error">("loading");
  const [plan, setPlan] = useState<string | null>(null);
  const [contractId, setContractId] = useState<string | null>(null);

  useEffect(() => {
    const sessionId = searchParams.get("session_id");

    if (!sessionId) {
      setStatus("error");
      return;
    }

    // Verify the checkout session
    verifyCheckoutSession(sessionId)
      .then((result) => {
        if (result.status === "paid") {
          setStatus("success");
          setPlan(result.plan || null);
          setContractId(result.contract_id || null);
        } else {
          setStatus("error");
        }
      })
      .catch(() => {
        setStatus("error");
      });
  }, [searchParams]);

  const handleContinue = () => {
    if (contractId) {
      // Redirect to processing page for this contract
      router.push(`/processing?contract_id=${contractId}`);
    } else if (plan === "unlimited") {
      // Redirect to dashboard
      router.push("/dashboard");
    } else {
      // Redirect to upload
      router.push("/upload");
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center px-6 py-20">
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        className="max-w-md w-full text-center"
      >
        {status === "loading" && (
          <div className="space-y-6">
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
              className="w-20 h-20 mx-auto rounded-full border-4 border-primary border-t-transparent"
            />
            <h1 className="text-2xl font-semibold">Verifying Payment...</h1>
            <p className="text-muted-foreground">
              Please wait while we confirm your payment.
            </p>
          </div>
        )}

        {status === "success" && (
          <div className="space-y-6">
            <motion.div
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ type: "spring", stiffness: 200, damping: 15 }}
            >
              <div className="w-20 h-20 rounded-full bg-emerald-100 flex items-center justify-center mx-auto">
                <CheckCircle2 className="w-10 h-10 text-emerald-600" />
              </div>
            </motion.div>

            <div>
              <h1 className="text-3xl font-semibold mb-2">Payment Successful!</h1>
              <p className="text-muted-foreground">
                {plan === "unlimited"
                  ? "You now have unlimited contract reviews for the month."
                  : "Your contract analysis has been unlocked."}
              </p>
            </div>

            {plan && (
              <div className="p-4 rounded-xl bg-muted/50">
                <p className="text-sm text-muted-foreground">Plan</p>
                <p className="font-semibold capitalize">
                  {plan === "unlimited" ? "Unlimited Monthly" : "Single Review"}
                </p>
              </div>
            )}

            <Button onClick={handleContinue} size="lg" className="w-full">
              {contractId
                ? "Continue to Analysis"
                : plan === "unlimited"
                ? "Go to Dashboard"
                : "Upload Contract"}
            </Button>
          </div>
        )}

        {status === "error" && (
          <div className="space-y-6">
            <div className="w-20 h-20 rounded-full bg-red-100 flex items-center justify-center mx-auto">
              <XCircle className="w-10 h-10 text-red-600" />
            </div>

            <div>
              <h1 className="text-3xl font-semibold mb-2">Payment Verification Failed</h1>
              <p className="text-muted-foreground">
                We couldn&apos;t verify your payment. If you were charged, please contact support.
              </p>
            </div>

            <div className="flex gap-3 justify-center">
              <Button variant="outline" onClick={() => router.push("/pricing")}>
                Try Again
              </Button>
              <Button onClick={() => router.push("/dashboard")}>Go to Dashboard</Button>
            </div>
          </div>
        )}
      </motion.div>
    </div>
  );
}
