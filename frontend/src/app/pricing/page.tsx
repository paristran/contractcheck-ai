"use client";

import { motion } from "framer-motion";
import { Check, HelpCircle, ArrowRight } from "lucide-react";
import Link from "next/link";
import { Header } from "@/components/shared/Header";
import { Footer } from "@/components/shared/Footer";
import { Button } from "@/components/ui/button";
import { PricingTable } from "@/components/shared/PricingTable";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const faqs = [
  {
    question: "How accurate is the AI analysis?",
    answer:
      "Our AI is trained on thousands of Australian property contracts and achieves 95%+ accuracy in identifying standard clauses and risks. However, we always recommend consulting with a qualified conveyancer for legal advice.",
  },
  {
    question: "What types of contracts do you support?",
    answer:
      "We support Contracts of Sale from all Australian states and territories, including NSW, VIC, QLD, WA, SA, TAS, ACT, and NT.",
  },
  {
    question: "How long does the analysis take?",
    answer:
      "Most contracts are analyzed within 3-5 minutes. Complex contracts may take slightly longer, but you'll receive your report promptly.",
  },
  {
    question: "Is my contract data secure?",
    answer:
      "Absolutely. We use bank-level encryption for all documents. Your contracts are processed securely and automatically deleted after 30 days. We never share your data with third parties.",
  },
  {
    question: "Can I get a refund if I'm not satisfied?",
    answer:
      "Yes, we offer a 100% money-back guarantee. If you're not satisfied with your analysis, contact us within 7 days for a full refund.",
  },
];

export default function PricingPage() {
  const handleSelectPlan = (plan: string) => {
    // Navigate to payment or signup
    console.log("Selected plan:", plan);
  };

  return (
    <div className="min-h-screen flex flex-col">
      <Header />

      <main className="flex-1 pt-32 pb-20">
        <div className="max-w-7xl mx-auto px-6">
          {/* Header */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-center mb-20"
          >
            <h1 className="mb-6">Simple, transparent pricing</h1>
            <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
              Choose the plan that works for you. No hidden fees. Cancel
              anytime.
            </p>
          </motion.div>

          {/* Pricing Cards */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
          >
            <PricingTable />
          </motion.div>

          {/* Features Comparison */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="mt-24"
          >
            <h2 className="text-3xl font-semibold text-center mb-12">
              What&apos;s included in every plan
            </h2>

            <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
              {[
                "Full contract analysis",
                "Risk assessment report",
                "Plain English summary",
                "Shareable report link",
                "PDF download",
                "Email delivery",
                "All Australian states",
                "Secure processing",
              ].map((feature, index) => (
                <motion.div
                  key={feature}
                  initial={{ opacity: 0, y: 10 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: true }}
                  transition={{ delay: index * 0.05 }}
                  className="flex items-center gap-3 p-4 rounded-xl bg-muted/30"
                >
                  <div className="w-5 h-5 rounded-full bg-primary flex items-center justify-center shrink-0">
                    <Check className="w-3 h-3 text-primary-foreground" />
                  </div>
                  <span className="text-sm font-medium">{feature}</span>
                </motion.div>
              ))}
            </div>
          </motion.div>

          {/* FAQ Section */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="mt-24"
          >
            <h2 className="text-3xl font-semibold text-center mb-12">
              Frequently asked questions
            </h2>

            <div className="max-w-3xl mx-auto space-y-4">
              {faqs.map((faq, index) => (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, y: 10 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: true }}
                  transition={{ delay: index * 0.05 }}
                >
                  <Card className="hover:shadow-md transition-shadow">
                    <CardHeader>
                      <CardTitle className="text-lg flex items-start gap-3">
                        <HelpCircle className="w-5 h-5 text-primary shrink-0 mt-0.5" />
                        {faq.question}
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <p className="text-muted-foreground leading-relaxed">
                        {faq.answer}
                      </p>
                    </CardContent>
                  </Card>
                </motion.div>
              ))}
            </div>
          </motion.div>

          {/* CTA */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="mt-24 text-center"
          >
            <h2 className="text-3xl font-semibold mb-4">
              Ready to analyze your first contract?
            </h2>
            <p className="text-muted-foreground mb-8">
              Get started in minutes. No credit card required for the first
              review.
            </p>
            <Link href="/upload">
              <Button size="xl" variant="premium" className="group">
                Get Started Free
                <ArrowRight className="w-5 h-5 ml-2 group-hover:translate-x-1 transition-transform" />
              </Button>
            </Link>
          </motion.div>
        </div>
      </main>

      <Footer />
    </div>
  );
}
