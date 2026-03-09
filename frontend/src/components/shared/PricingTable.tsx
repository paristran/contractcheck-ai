"use client";

import { motion } from "framer-motion";
import { Check } from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

interface PricingPlan {
  name: string;
  price: string;
  period: string;
  description: string;
  features: string[];
  popular?: boolean;
  cta: string;
  onClick: () => void;
}

interface PricingTableProps {
  plans?: PricingPlan[];
}

const defaultPlans: PricingPlan[] = [
  {
    name: "Single Review",
    price: "$29",
    period: "per contract",
    description: "Perfect for one-time property purchases",
    features: [
      "Full contract analysis",
      "Risk assessment report",
      "1-page buyer summary",
      "Shareable report link",
      "Email delivery",
    ],
    cta: "Get Started",
    onClick: () => console.log("Single plan selected"),
  },
  {
    name: "Unlimited",
    price: "$49",
    period: "per month",
    description: "For serious property investors",
    features: [
      "Unlimited contract reviews",
      "Priority processing",
      "Advanced risk analysis",
      "API access",
      "Priority support",
      "Custom reports",
    ],
    popular: true,
    cta: "Start Free Trial",
    onClick: () => console.log("Unlimited plan selected"),
  },
];

export function PricingTable({ plans = defaultPlans }: PricingTableProps) {
  return (
    <div className="grid md:grid-cols-2 gap-8 max-w-4xl mx-auto">
      {plans.map((plan, index) => (
        <motion.div
          key={plan.name}
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ delay: index * 0.1, duration: 0.5 }}
        >
          <Card
            className={cn(
              "relative h-full transition-all duration-300 hover:-translate-y-2",
              plan.popular
                ? "border-2 border-primary shadow-xl shadow-primary/10"
                : "border hover:shadow-lg"
            )}
          >
            {plan.popular && (
              <div className="absolute -top-4 left-1/2 -translate-x-1/2">
                <span className="bg-primary text-primary-foreground text-sm font-medium px-4 py-1 rounded-full shadow-lg">
                  Most Popular
                </span>
              </div>
            )}

            <CardHeader className="text-center pb-2 pt-8">
              <CardTitle className="text-2xl">{plan.name}</CardTitle>
              <p className="text-muted-foreground mt-2">{plan.description}</p>
            </CardHeader>

            <CardContent className="space-y-6">
              <div className="text-center">
                <span className="text-5xl font-bold">{plan.price}</span>
                <span className="text-muted-foreground ml-2">{plan.period}</span>
              </div>

              <ul className="space-y-3">
                {plan.features.map((feature) => (
                  <li key={feature} className="flex items-center gap-3">
                    <div
                      className={cn(
                        "w-5 h-5 rounded-full flex items-center justify-center shrink-0",
                        plan.popular ? "bg-primary" : "bg-muted"
                      )}
                    >
                      <Check
                        className={cn(
                          "w-3 h-3",
                          plan.popular
                            ? "text-primary-foreground"
                            : "text-muted-foreground"
                        )}
                      />
                    </div>
                    <span className="text-sm">{feature}</span>
                  </li>
                ))}
              </ul>

              <Button
                onClick={plan.onClick}
                variant={plan.popular ? "premium" : "default"}
                size="lg"
                className="w-full"
              >
                {plan.cta}
              </Button>
            </CardContent>
          </Card>
        </motion.div>
      ))}
    </div>
  );
}
