"use client";

import { motion } from "framer-motion";
import Link from "next/link";
import {
  Sparkles,
  Upload,
  Shield,
  AlertTriangle,
  CheckCircle2,
  Info,
  Home,
  MapPin,
  DollarSign,
  Calendar,
  Percent,
  ExternalLink,
  Share2,
  Lock,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { RiskScoreComponent } from "@/components/report/RiskScoreComponent";
import { cn } from "@/lib/utils";

interface Risk {
  id: string;
  severity: "low" | "medium" | "high";
  category: string;
  title: string;
  description: string;
  recommendation: string;
}

interface FinancialTerms {
  purchase_price: number;
  deposit_amount: number;
  deposit_percentage: number;
  settlement_period: number;
  settlement_date: string;
}

interface Report {
  id: string;
  contract_id: string;
  risk_score: number;
  summary: string;
  risks: Risk[];
  property_address: string;
  financial_terms: FinancialTerms;
  share_token: string;
  is_shared: boolean;
  created_at: string;
}

interface SharedReportClientProps {
  report: Report;
}

export default function SharedReportClient({ report }: SharedReportClientProps) {
  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat("en-AU", {
      style: "currency",
      currency: "AUD",
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(amount);
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString("en-AU", {
      day: "numeric",
      month: "long",
      year: "numeric",
    });
  };

  const financialItems = [
    {
      icon: DollarSign,
      label: "Purchase Price",
      value: formatCurrency(report.financial_terms.purchase_price),
      highlight: true,
    },
    {
      icon: Percent,
      label: "Deposit",
      value: `${formatCurrency(report.financial_terms.deposit_amount)} (${report.financial_terms.deposit_percentage}%)`,
    },
    {
      icon: Calendar,
      label: "Settlement Period",
      value: `${report.financial_terms.settlement_period} days`,
    },
  ];

  const severityConfig = {
    low: {
      icon: CheckCircle2,
      color: "emerald",
      bg: "bg-emerald-50",
      border: "border-emerald-200",
      iconColor: "text-emerald-600",
      badge: "bg-emerald-100 text-emerald-700",
    },
    medium: {
      icon: AlertTriangle,
      color: "amber",
      bg: "bg-amber-50",
      border: "border-amber-200",
      iconColor: "text-amber-600",
      badge: "bg-amber-100 text-amber-700",
    },
    high: {
      icon: Shield,
      color: "red",
      bg: "bg-red-50",
      border: "border-red-200",
      iconColor: "text-red-600",
      badge: "bg-red-100 text-red-700",
    },
  };

  const copyShareLink = () => {
    navigator.clipboard.writeText(window.location.href);
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-background to-muted/30">
      {/* Header */}
      <header className="sticky top-0 z-50 bg-background/80 backdrop-blur-lg border-b">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <Link href="/" className="flex items-center gap-2">
              <div className="w-10 h-10 rounded-xl bg-primary flex items-center justify-center">
                <Shield className="w-5 h-5 text-primary-foreground" />
              </div>
              <span className="font-semibold text-xl">ContractCheck AI</span>
            </Link>
            
            <div className="flex items-center gap-3">
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <Lock className="w-4 h-4" />
                Shared Report
              </div>
              <Link href="/upload">
                <Button className="gap-2">
                  <Upload className="w-4 h-4" />
                  Upload another contract
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-12">
        {/* Property Address Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-12"
        >
          <div className="flex items-center gap-2 text-muted-foreground mb-4">
            <Share2 className="w-4 h-4" />
            <span className="text-sm">Shared Property Contract Analysis</span>
          </div>
          <h1 className="text-3xl md:text-4xl font-bold mb-2">
            {report.property_address}
          </h1>
          <p className="text-muted-foreground">
            Analysis generated on {formatDate(report.created_at)}
          </p>
        </motion.div>

        {/* Main Grid */}
        <div className="grid lg:grid-cols-3 gap-8">
          {/* Left Column - Risk Score & Financial Terms */}
          <div className="lg:col-span-1 space-y-8">
            {/* Risk Score */}
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.1 }}
            >
              <Card className="text-center py-8 border-2">
                <CardContent>
                  <RiskScoreComponent score={report.risk_score} size="lg" />
                </CardContent>
              </Card>
            </motion.div>

            {/* Financial Terms */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
            >
              <Card className="border-2 border-primary/10 bg-gradient-to-br from-primary/5 to-transparent">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Home className="w-5 h-5 text-primary" />
                    Financial Terms
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid gap-4">
                    {financialItems.map((item, index) => {
                      const Icon = item.icon;
                      return (
                        <motion.div
                          key={item.label}
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: 0.3 + index * 0.1 }}
                          className="flex items-start gap-4"
                        >
                          <div className="w-10 h-10 rounded-xl bg-background flex items-center justify-center shrink-0 shadow-sm">
                            <Icon className="w-5 h-5 text-muted-foreground" />
                          </div>
                          <div className="flex-1 min-w-0">
                            <p className="text-sm text-muted-foreground">{item.label}</p>
                            <p className={`font-medium ${item.highlight ? "text-lg" : "text-base"}`}>
                              {item.value}
                            </p>
                          </div>
                        </motion.div>
                      );
                    })}
                  </div>
                </CardContent>
              </Card>
            </motion.div>

            {/* CTA Card */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
            >
              <Card className="bg-primary text-primary-foreground">
                <CardContent className="py-6">
                  <h3 className="font-semibold text-lg mb-2">
                    Analyse Your Contract
                  </h3>
                  <p className="text-primary-foreground/80 text-sm mb-4">
                    Get instant AI-powered analysis of your property contract
                  </p>
                  <Link href="/upload">
                    <Button variant="secondary" className="w-full gap-2">
                      <Upload className="w-4 h-4" />
                      Upload another contract
                    </Button>
                  </Link>
                </CardContent>
              </Card>
            </motion.div>
          </div>

          {/* Right Column - Summary & Risks */}
          <div className="lg:col-span-2 space-y-8">
            {/* AI Summary */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
            >
              <Card className="border-2 border-primary/10">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Sparkles className="w-5 h-5 text-primary" />
                    AI Summary
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-muted-foreground leading-relaxed">
                    {report.summary}
                  </p>
                </CardContent>
              </Card>
            </motion.div>

            {/* Key Risks */}
            <div>
              <motion.h2
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 0.3 }}
                className="text-2xl font-semibold mb-6"
              >
                Key Risks Identified
              </motion.h2>

              <div className="space-y-4">
                {report.risks.map((riskItem, index) => {
                  const config = severityConfig[riskItem.severity];
                  const Icon = config.icon;

                  return (
                    <motion.div
                      key={riskItem.id}
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: 0.4 + index * 0.1 }}
                    >
                      <Card
                        className={cn(
                          "border-2 hover:shadow-lg transition-all duration-300 hover:-translate-y-1",
                          config.border,
                          config.bg
                        )}
                      >
                        <CardHeader className="pb-3">
                          <div className="flex items-start justify-between">
                            <div className="flex items-center gap-3">
                              <div
                                className={cn(
                                  "w-10 h-10 rounded-xl flex items-center justify-center bg-white/80",
                                  config.iconColor
                                )}
                              >
                                <Icon className="w-5 h-5" />
                              </div>
                              <div>
                                <CardTitle className="text-lg">{riskItem.title}</CardTitle>
                                <p className="text-sm text-muted-foreground">{riskItem.category}</p>
                              </div>
                            </div>
                            <span
                              className={cn(
                                "px-3 py-1 rounded-full text-xs font-medium capitalize",
                                config.badge
                              )}
                            >
                              {riskItem.severity}
                            </span>
                          </div>
                        </CardHeader>

                        <CardContent className="space-y-4">
                          <div>
                            <p className="text-sm font-medium mb-1">Issue</p>
                            <p className="text-sm text-muted-foreground leading-relaxed">
                              {riskItem.description}
                            </p>
                          </div>

                          <div className="pt-3 border-t border-border/50">
                            <div className="flex items-start gap-2">
                              <Info className="w-4 h-4 mt-0.5 text-primary shrink-0" />
                              <div>
                                <p className="text-sm font-medium mb-1">Recommendation</p>
                                <p className="text-sm text-muted-foreground leading-relaxed">
                                  {riskItem.recommendation}
                                </p>
                              </div>
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    </motion.div>
                  );
                })}
              </div>
            </div>
          </div>
        </div>

        {/* Disclaimer */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.6 }}
          className="mt-16 p-6 rounded-2xl bg-muted/30 border"
        >
          <div className="flex items-start gap-4">
            <Shield className="w-5 h-5 text-muted-foreground mt-1 shrink-0" />
            <div className="text-sm text-muted-foreground">
              <p className="font-medium mb-1">Disclaimer</p>
              <p>
                This AI-generated report is for informational purposes only and
                does not constitute legal advice. Always consult with a qualified
                conveyancer or solicitor before making property decisions.
                ContractCheck AI is not liable for any decisions made based on
                this analysis.
              </p>
            </div>
          </div>
        </motion.div>

        {/* Bottom CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.7 }}
          className="mt-12 text-center"
        >
          <div className="inline-flex items-center gap-4 p-6 rounded-2xl bg-muted/50 border">
            <div className="text-left">
              <p className="font-medium mb-1">Need to analyse your own contract?</p>
              <p className="text-sm text-muted-foreground">
                Get instant AI-powered analysis in minutes
              </p>
            </div>
            <Link href="/upload">
              <Button size="lg" className="gap-2">
                <Upload className="w-4 h-4" />
                Upload your contract
                <ExternalLink className="w-4 h-4" />
              </Button>
            </Link>
          </div>
        </motion.div>
      </main>

      {/* Footer */}
      <footer className="border-t mt-20">
        <div className="max-w-7xl mx-auto px-6 py-8">
          <div className="flex flex-col md:flex-row items-center justify-between gap-4">
            <div className="flex items-center gap-2">
              <Shield className="w-5 h-5 text-primary" />
              <span className="font-medium">ContractCheck AI</span>
            </div>
            <p className="text-sm text-muted-foreground">
              © {new Date().getFullYear()} ContractCheck AI. All rights reserved.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
