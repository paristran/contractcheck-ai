"use client";

import { motion } from "framer-motion";
import { CreditCard, Shield, Zap, ArrowRight } from "lucide-react";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { PRICING, redirectToCheckout } from "@/lib/stripe";
import { useState } from "react";

interface PaymentRequiredProps {
  contractId?: string;
  onPlanSelect?: (plan: "single" | "unlimited") => void;
}

export function PaymentRequired({ contractId, onPlanSelect }: PaymentRequiredProps) {
  const [loading, setLoading] = useState<string | null>(null);

  const handleSelectPlan = async (plan: "single" | "unlimited") => {
    setLoading(plan);
    
    if (onPlanSelect) {
      onPlanSelect(plan);
      return;
    }

    try {
      await redirectToCheckout(plan, contractId);
    } catch (error) {
      console.error("Checkout error:", error);
      setLoading(null);
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="text-center mb-12"
      >
        <div className="w-16 h-16 rounded-2xl bg-primary/10 flex items-center justify-center mx-auto mb-6">
          <CreditCard className="w-8 h-8 text-primary" />
        </div>
        <h2 className="text-3xl font-semibold mb-4">Payment Required</h2>
        <p className="text-muted-foreground max-w-lg mx-auto">
          Choose a plan to unlock your contract analysis. Your payment is secure
          and processed by Stripe.
        </p>
      </motion.div>

      <div className="grid md:grid-cols-2 gap-6">
        {/* Single Review */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          <Card className="h-full hover:shadow-lg transition-shadow">
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                <span>Single Review</span>
                <span className="text-3xl">${PRICING.single.price}</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              <p className="text-muted-foreground">
                Perfect for one-time property purchases.
              </p>

              <ul className="space-y-3">
                {[
                  "Full AI contract analysis",
                  "Risk assessment report",
                  "Plain English summary",
                  "Shareable report link",
                  "PDF download",
                ].map((feature) => (
                  <li key={feature} className="flex items-center gap-2">
                    <div className="w-5 h-5 rounded-full bg-primary/10 flex items-center justify-center">
                      <Zap className="w-3 h-3 text-primary" />
                    </div>
                    <span className="text-sm">{feature}</span>
                  </li>
                ))}
              </ul>

              <Button
                onClick={() => handleSelectPlan("single")}
                disabled={loading !== null}
                className="w-full"
                size="lg"
              >
                {loading === "single" ? (
                  "Redirecting..."
                ) : (
                  <>
                    Pay ${PRICING.single.price}
                    <ArrowRight className="w-4 h-4 ml-2" />
                  </>
                )}
              </Button>
            </CardContent>
          </Card>
        </motion.div>

        {/* Unlimited */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
        >
          <Card className="h-full border-2 border-primary shadow-lg relative">
            <div className="absolute -top-3 left-1/2 -translate-x-1/2">
              <span className="bg-primary text-primary-foreground text-xs font-medium px-3 py-1 rounded-full">
                Best Value
              </span>
            </div>
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                <span>Unlimited</span>
                <div className="text-right">
                  <span className="text-3xl">${PRICING.unlimited.price}</span>
                  <span className="text-muted-foreground text-sm">/mo</span>
                </div>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              <p className="text-muted-foreground">
                For serious property investors and buyers.
              </p>

              <ul className="space-y-3">
                {[
                  "Unlimited contract reviews",
                  "Priority processing",
                  "Advanced risk analysis",
                  "API access",
                  "Priority support",
                ].map((feature) => (
                  <li key={feature} className="flex items-center gap-2">
                    <div className="w-5 h-5 rounded-full bg-primary flex items-center justify-center">
                      <Zap className="w-3 h-3 text-primary-foreground" />
                    </div>
                    <span className="text-sm">{feature}</span>
                  </li>
                ))}
              </ul>

              <Button
                onClick={() => handleSelectPlan("unlimited")}
                disabled={loading !== null}
                variant="premium"
                className="w-full"
                size="lg"
              >
                {loading === "unlimited" ? (
                  "Redirecting..."
                ) : (
                  <>
                    Subscribe ${PRICING.unlimited.price}/mo
                    <ArrowRight className="w-4 h-4 ml-2" />
                  </>
                )}
              </Button>
            </CardContent>
          </Card>
        </motion.div>
      </div>

      {/* Trust Badges */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.4 }}
        className="mt-12 flex flex-wrap justify-center gap-8 text-sm text-muted-foreground"
      >
        <div className="flex items-center gap-2">
          <Shield className="w-5 h-5" />
          <span>Secure payment via Stripe</span>
        </div>
        <div className="flex items-center gap-2">
          <CreditCard className="w-5 h-5" />
          <span>All major cards accepted</span>
        </div>
        <div className="flex items-center gap-2">
          <Zap className="w-5 h-5" />
          <span>Cancel anytime</span>
        </div>
      </motion.div>
    </div>
  );
}
