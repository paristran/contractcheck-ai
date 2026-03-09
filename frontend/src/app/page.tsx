"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import {
  FileSearch,
  Shield,
  Zap,
  Lock,
  ArrowRight,
  CheckCircle2,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Header } from "@/components/shared/Header";
import { Footer } from "@/components/shared/Footer";

export default function LandingPage() {
  const features = [
    {
      icon: Shield,
      title: "Risk Detection",
      description:
        "Identifies hidden clauses, unusual terms, and potential issues in your contract that could cost you later.",
    },
    {
      icon: Zap,
      title: "Instant Analysis",
      description:
        "Get a comprehensive report in minutes, not days. Our AI works 24/7 to deliver insights when you need them.",
    },
    {
      icon: Lock,
      title: "Bank-Level Security",
      description:
        "Your documents are encrypted and processed securely. We never store your contracts longer than needed.",
    },
  ];

  const trustedBy = [
    "Ray White",
    "LJ Hooker",
    "McGrath",
    "Raine & Horne",
    "Richardson",
  ];

  return (
    <div className="min-h-screen flex flex-col">
      <Header />

      <main className="flex-1 pt-20">
        {/* Hero Section */}
        <section className="relative overflow-hidden">
          {/* Background gradient */}
          <div className="absolute inset-0 bg-gradient-to-b from-primary/5 via-transparent to-transparent" />

          <div className="max-w-7xl mx-auto px-6 pt-24 pb-32 relative">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6 }}
              className="text-center max-w-4xl mx-auto"
            >
              <motion.div
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.2 }}
                className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-primary/10 text-primary text-sm font-medium mb-8"
              >
                <FileSearch className="w-4 h-4" />
                Trusted by 10,000+ property buyers
              </motion.div>

              <h1 className="mb-6">
                Upload a property contract and get an instant risk report.
              </h1>

              <p className="text-xl text-muted-foreground mb-10 max-w-2xl mx-auto leading-relaxed">
                Our AI analyzes your Contract of Sale in minutes, highlighting
                risks and giving you the clarity to make confident decisions.
              </p>

              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.4 }}
                className="flex flex-col sm:flex-row gap-4 justify-center"
              >
                <Link href="/upload">
                  <Button size="xl" variant="premium" className="group">
                    Analyze Your Contract
                    <ArrowRight className="w-5 h-5 ml-2 group-hover:translate-x-1 transition-transform" />
                  </Button>
                </Link>
                <Link href="/pricing">
                  <Button size="xl" variant="outline">
                    View Pricing
                  </Button>
                </Link>
              </motion.div>
            </motion.div>

            {/* Hero Image/Preview */}
            <motion.div
              initial={{ opacity: 0, y: 40 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.6, duration: 0.8 }}
              className="mt-20 relative"
            >
              <div className="absolute inset-0 bg-gradient-to-t from-background via-transparent to-transparent z-10" />
              <div className="rounded-3xl border shadow-2xl overflow-hidden bg-card">
                <div className="aspect-[16/9] bg-gradient-to-br from-primary/10 via-muted to-secondary/10 flex items-center justify-center">
                  <div className="text-center p-8">
                    <div className="w-24 h-24 rounded-3xl bg-primary/20 flex items-center justify-center mx-auto mb-6">
                      <FileSearch className="w-12 h-12 text-primary" />
                    </div>
                    <p className="text-xl font-medium text-muted-foreground">
                      Interactive report preview coming soon
                    </p>
                  </div>
                </div>
              </div>
            </motion.div>
          </div>
        </section>

        {/* Trusted By */}
        <section className="py-16 border-y bg-muted/20">
          <div className="max-w-7xl mx-auto px-6">
            <p className="text-center text-sm text-muted-foreground mb-8">
              TRUSTED BY BUYERS FROM AUSTRALIA&apos;S LEADING AGENCIES
            </p>
            <div className="flex flex-wrap justify-center items-center gap-12 opacity-50">
              {trustedBy.map((company) => (
                <span
                  key={company}
                  className="text-2xl font-semibold text-muted-foreground"
                >
                  {company}
                </span>
              ))}
            </div>
          </div>
        </section>

        {/* Features Section */}
        <section id="features" className="py-32">
          <div className="max-w-7xl mx-auto px-6">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              className="text-center mb-20"
            >
              <h2 className="mb-6">
                Everything you need to review a contract.
              </h2>
              <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
                Our AI-powered platform gives you the insights that used to take
                days and cost hundreds of dollars.
              </p>
            </motion.div>

            <div className="grid md:grid-cols-3 gap-8">
              {features.map((feature, index) => {
                const Icon = feature.icon;
                return (
                  <motion.div
                    key={feature.title}
                    initial={{ opacity: 0, y: 20 }}
                    whileInView={{ opacity: 1, y: 0 }}
                    viewport={{ once: true }}
                    transition={{ delay: index * 0.1 }}
                    className="group p-8 rounded-3xl border bg-card hover:shadow-xl hover:-translate-y-1 transition-all duration-300"
                  >
                    <div className="w-14 h-14 rounded-2xl bg-primary/10 flex items-center justify-center mb-6 group-hover:bg-primary group-hover:text-primary-foreground transition-colors">
                      <Icon className="w-7 h-7" />
                    </div>
                    <h3 className="text-xl font-semibold mb-3">
                      {feature.title}
                    </h3>
                    <p className="text-muted-foreground leading-relaxed">
                      {feature.description}
                    </p>
                  </motion.div>
                );
              })}
            </div>
          </div>
        </section>

        {/* How It Works */}
        <section className="py-32 bg-muted/20">
          <div className="max-w-7xl mx-auto px-6">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              className="text-center mb-20"
            >
              <h2 className="mb-6">Three steps. Complete clarity.</h2>
              <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
                From upload to insights in under 5 minutes.
              </p>
            </motion.div>

            <div className="grid md:grid-cols-3 gap-8">
              {[
                {
                  step: "01",
                  title: "Upload",
                  description:
                    "Drag and drop your Contract of Sale PDF. We support all Australian property contracts.",
                },
                {
                  step: "02",
                  title: "Analyze",
                  description:
                    "Our AI extracts key terms, identifies risks, and compares against thousands of contracts.",
                },
                {
                  step: "03",
                  title: "Review",
                  description:
                    "Get a clear, plain-English report with risk scores and recommendations.",
                },
              ].map((item, index) => (
                <motion.div
                  key={item.step}
                  initial={{ opacity: 0, y: 20 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: true }}
                  transition={{ delay: index * 0.1 }}
                  className="relative"
                >
                  <div className="text-8xl font-bold text-primary/10 absolute -top-4 -left-2">
                    {item.step}
                  </div>
                  <div className="relative pt-16">
                    <h3 className="text-2xl font-semibold mb-3">{item.title}</h3>
                    <p className="text-muted-foreground leading-relaxed">
                      {item.description}
                    </p>
                  </div>
                </motion.div>
              ))}
            </div>
          </div>
        </section>

        {/* CTA Section */}
        <section className="py-32">
          <div className="max-w-4xl mx-auto px-6 text-center">
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              whileInView={{ opacity: 1, scale: 1 }}
              viewport={{ once: true }}
              className="rounded-3xl bg-gradient-to-br from-primary via-primary to-violet-600 p-16 text-white"
            >
              <h2 className="text-white mb-6">
                Ready to understand your contract?
              </h2>
              <p className="text-xl text-white/80 mb-10 max-w-xl mx-auto">
                Join thousands of Australian property buyers who&apos;ve made
                informed decisions with ContractCheck AI.
              </p>
              <Link href="/upload">
                <Button
                  size="xl"
                  className="bg-white text-primary hover:bg-white/90 group"
                >
                  Get Started Now
                  <ArrowRight className="w-5 h-5 ml-2 group-hover:translate-x-1 transition-transform" />
                </Button>
              </Link>
            </motion.div>
          </div>
        </section>

        {/* Benefits */}
        <section className="py-32 border-t">
          <div className="max-w-7xl mx-auto px-6">
            <div className="grid md:grid-cols-2 gap-16 items-center">
              <div>
                <h2 className="mb-6">
                  The clarity you deserve. The speed you need.
                </h2>
                <p className="text-xl text-muted-foreground mb-8">
                  Property contracts are complex. Our AI makes them simple.
                </p>
                <ul className="space-y-4">
                  {[
                    "Plain English explanations, not legal jargon",
                    "Identifies 50+ types of risks and unusual clauses",
                    "1-page summary you can share with family",
                    "Generated in under 5 minutes",
                    "Works with all Australian states and territories",
                  ].map((benefit) => (
                    <li key={benefit} className="flex items-start gap-3">
                      <CheckCircle2 className="w-5 h-5 text-primary mt-1 shrink-0" />
                      <span>{benefit}</span>
                    </li>
                  ))}
                </ul>
              </div>

              <div className="relative">
                <div className="aspect-square rounded-3xl bg-gradient-to-br from-primary/20 via-muted to-secondary/20 flex items-center justify-center">
                  <div className="w-3/4 h-3/4 rounded-2xl bg-card shadow-xl flex items-center justify-center">
                    <div className="text-center">
                      <div className="text-6xl font-bold text-primary mb-2">97</div>
                      <p className="text-muted-foreground">Risk Score</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  );
}
