"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import {
  ArrowLeft,
  Download,
  Printer,
  FileText,
  Sparkles,
} from "lucide-react";
import Link from "next/link";
import { Header } from "@/components/shared/Header";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { RiskScoreComponent } from "@/components/report/RiskScoreComponent";
import { ReportCard } from "@/components/report/ReportCard";
import { PropertySummary } from "@/components/report/PropertySummary";
import { ShareButton } from "@/components/shared/ShareButton";
import type { Report, Risk, FinancialTerms } from "@/lib/api";

// Mock data for demo
const mockReport: Report = {
  id: "rpt_123",
  contract_id: "cnt_456",
  risk_score: 32,
  summary: `This contract appears to be relatively standard with a few areas requiring attention. The settlement period of 42 days is shorter than the typical 60-90 days, which may require quick financing arrangements. The special condition regarding the pool equipment should be reviewed carefully to ensure compliance within the 14-day period. Overall, this represents a low-to-medium risk purchase with no major red flags identified.`,
  risks: [
    {
      id: "risk_1",
      severity: "medium",
      category: "Settlement Terms",
      title: "Short Settlement Period",
      description:
        "The contract specifies a 42-day settlement period, which is shorter than the typical 60-90 day period. This may put pressure on your financing arrangements and preparation.",
      recommendation:
        "Contact your lender immediately to confirm they can meet this timeline. Consider requesting a settlement extension if needed.",
    },
    {
      id: "risk_2",
      severity: "medium",
      category: "Special Conditions",
      title: "Pool Equipment Compliance",
      description:
        "Special condition 4.2 requires pool equipment to meet current safety standards within 14 days of settlement. This could result in unexpected costs.",
      recommendation:
        "Arrange a pool inspection before exchange to identify any required upgrades. Budget $500-2,000 for potential compliance work.",
    },
    {
      id: "risk_3",
      severity: "low",
      category: "Deposit Terms",
      title: "Above-Standard Deposit",
      description:
        "The required deposit of 12.5% is higher than the typical 10%. While not unusual in competitive markets, it represents additional upfront capital.",
      recommendation:
        "Ensure you have sufficient funds available. Consider negotiating to 10% if the market conditions allow.",
    },
  ] as Risk[],
  clauses: [],
  property_address: "42 Harbour View Drive, Surfers Paradise QLD 4217",
  financial_terms: {
    purchase_price: 1250000,
    deposit_amount: 156250,
    deposit_percentage: 12.5,
    settlement_period: 42,
    settlement_date: "2026-04-18",
  } as FinancialTerms,
  share_token: "shr_abc123xyz",
  is_shared: false,
  created_at: new Date().toISOString(),
};

export default function ReportPage() {
  const report = mockReport; // In production, fetch from API
  const shareUrl = `https://contractcheck.ai/report/shared/${report.share_token}`;

  return (
    <div className="min-h-screen flex flex-col">
      <Header />

      <main className="flex-1 pt-32 pb-20">
        <div className="max-w-7xl mx-auto px-6">
          {/* Header */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-12"
          >
            <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
              <div>
                <Link href="/dashboard">
                  <Button variant="ghost" className="mb-4 group">
                    <ArrowLeft className="w-4 h-4 mr-2 group-hover:-translate-x-1 transition-transform" />
                    Back to Dashboard
                  </Button>
                </Link>
                <h1>Your Contract Analysis</h1>
                <p className="text-muted-foreground mt-2">
                  Generated on {new Date(report.created_at).toLocaleDateString("en-AU", {
                    day: "numeric",
                    month: "long",
                    year: "numeric",
                  })}
                </p>
              </div>

              <div className="flex gap-3">
                <ShareButton shareUrl={shareUrl} />
                <Button variant="outline" size="default">
                  <Download className="w-4 h-4 mr-2" />
                  Download PDF
                </Button>
                <Button variant="outline" size="default">
                  <Printer className="w-4 h-4 mr-2" />
                  Print
                </Button>
              </div>
            </div>
          </motion.div>

          {/* Main Grid */}
          <div className="grid lg:grid-cols-3 gap-8">
            {/* Left Column - Risk Score & Summary */}
            <div className="lg:col-span-1 space-y-8">
              {/* Risk Score */}
              <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.1 }}
              >
                <Card className="text-center py-8">
                  <CardContent>
                    <RiskScoreComponent score={report.risk_score} size="lg" />
                  </CardContent>
                </Card>
              </motion.div>

              {/* Property Summary */}
              <PropertySummary
                address={report.property_address}
                financialTerms={report.financial_terms}
              />
            </div>

            {/* Right Column - Risks & Summary */}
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
                  {report.risks.map((risk, index) => (
                    <ReportCard key={risk.id} risk={risk} index={index} />
                  ))}
                </div>
              </div>
            </div>
          </div>

          {/* Disclaimer */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.5 }}
            className="mt-16 p-6 rounded-2xl bg-muted/30 border"
          >
            <div className="flex items-start gap-4">
              <FileText className="w-5 h-5 text-muted-foreground mt-1 shrink-0" />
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
        </div>
      </main>
    </div>
  );
}
