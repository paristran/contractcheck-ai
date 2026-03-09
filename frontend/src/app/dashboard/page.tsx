"use client";

import { motion } from "framer-motion";
import Link from "next/link";
import {
  Plus,
  FileText,
  Clock,
  CheckCircle2,
  AlertCircle,
  TrendingUp,
} from "lucide-react";
import { Header } from "@/components/shared/Header";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { RiskScoreComponent } from "@/components/report/RiskScoreComponent";
import { cn } from "@/lib/utils";

// Mock data for demo
const mockContracts = [
  {
    id: "cnt_001",
    file_name: "42_Harbour_View_Drive_Contract.pdf",
    property_address: "42 Harbour View Drive, Surfers Paradise QLD 4217",
    status: "completed",
    risk_score: 32,
    created_at: "2026-03-07T10:30:00Z",
  },
  {
    id: "cnt_002",
    file_name: "15_Smith_Street_Contract.pdf",
    property_address: "15 Smith Street, Bondi NSW 2026",
    status: "completed",
    risk_score: 45,
    created_at: "2026-03-05T14:20:00Z",
  },
  {
    id: "cnt_003",
    file_name: "88_Collins_St_Contract.pdf",
    property_address: "88 Collins Street, Melbourne VIC 3000",
    status: "processing",
    risk_score: null,
    created_at: "2026-03-07T15:00:00Z",
  },
  {
    id: "cnt_004",
    file_name: "3_Beach_Road_Contract.pdf",
    property_address: "3 Beach Road, Manly NSW 2095",
    status: "pending",
    risk_score: null,
    created_at: "2026-03-07T16:45:00Z",
  },
];

const stats = [
  {
    label: "Contracts Analyzed",
    value: "12",
    change: "+3 this month",
    icon: FileText,
  },
  {
    label: "Average Risk Score",
    value: "38",
    change: "Below average",
    icon: TrendingUp,
  },
  {
    label: "Processing",
    value: "1",
    change: "In progress",
    icon: Clock,
  },
];

export default function DashboardPage() {
  const contracts = mockContracts; // In production, fetch from API

  const getStatusBadge = (status: string) => {
    const config = {
      completed: {
        icon: CheckCircle2,
        text: "Completed",
        className: "bg-emerald-100 text-emerald-700",
      },
      processing: {
        icon: Clock,
        text: "Processing",
        className: "bg-blue-100 text-blue-700",
      },
      pending: {
        icon: AlertCircle,
        text: "Pending",
        className: "bg-amber-100 text-amber-700",
      },
      failed: {
        icon: AlertCircle,
        text: "Failed",
        className: "bg-red-100 text-red-700",
      },
    };

    const { icon: Icon, text, className } = config[status as keyof typeof config] || config.pending;

    return (
      <span
        className={cn(
          "inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium",
          className
        )}
      >
        <Icon className="w-3 h-3" />
        {text}
      </span>
    );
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
            className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 mb-12"
          >
            <div>
              <h1>Dashboard</h1>
              <p className="text-muted-foreground mt-2">
                Manage your contract analyses
              </p>
            </div>

            <Link href="/upload">
              <Button size="lg" variant="premium" className="group">
                <Plus className="w-5 h-5 mr-2 group-hover:rotate-90 transition-transform" />
                New Analysis
              </Button>
            </Link>
          </motion.div>

          {/* Stats */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="grid sm:grid-cols-3 gap-6 mb-12"
          >
            {stats.map((stat, index) => {
              const Icon = stat.icon;
              return (
                <Card key={stat.label} className="hover:shadow-lg transition-shadow">
                  <CardContent className="pt-6">
                    <div className="flex items-start justify-between">
                      <div>
                        <p className="text-sm text-muted-foreground mb-1">
                          {stat.label}
                        </p>
                        <p className="text-4xl font-bold">{stat.value}</p>
                        <p className="text-sm text-muted-foreground mt-1">
                          {stat.change}
                        </p>
                      </div>
                      <div className="w-12 h-12 rounded-xl bg-primary/10 flex items-center justify-center">
                        <Icon className="w-6 h-6 text-primary" />
                      </div>
                    </div>
                  </CardContent>
                </Card>
              );
            })}
          </motion.div>

          {/* Contracts Table */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
          >
            <Card>
              <CardHeader>
                <CardTitle>Recent Contracts</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="border-b">
                        <th className="text-left py-4 px-4 font-medium text-muted-foreground">
                          Property
                        </th>
                        <th className="text-left py-4 px-4 font-medium text-muted-foreground">
                          Status
                        </th>
                        <th className="text-left py-4 px-4 font-medium text-muted-foreground">
                          Risk Score
                        </th>
                        <th className="text-left py-4 px-4 font-medium text-muted-foreground">
                          Date
                        </th>
                        <th className="text-right py-4 px-4 font-medium text-muted-foreground">
                          Action
                        </th>
                      </tr>
                    </thead>
                    <tbody>
                      {contracts.map((contract, index) => (
                        <motion.tr
                          key={contract.id}
                          initial={{ opacity: 0, y: 10 }}
                          animate={{ opacity: 1, y: 0 }}
                          transition={{ delay: 0.1 + index * 0.05 }}
                          className="border-b last:border-0 hover:bg-muted/30 transition-colors"
                        >
                          <td className="py-4 px-4">
                            <div className="flex items-center gap-3">
                              <div className="w-10 h-10 rounded-xl bg-muted flex items-center justify-center shrink-0">
                                <FileText className="w-5 h-5 text-muted-foreground" />
                              </div>
                              <div>
                                <p className="font-medium truncate max-w-xs">
                                  {contract.property_address}
                                </p>
                                <p className="text-sm text-muted-foreground">
                                  {contract.file_name}
                                </p>
                              </div>
                            </div>
                          </td>
                          <td className="py-4 px-4">
                            {getStatusBadge(contract.status)}
                          </td>
                          <td className="py-4 px-4">
                            {contract.risk_score !== null ? (
                              <div className="flex items-center gap-3">
                                <RiskScoreComponent
                                  score={contract.risk_score}
                                  size="sm"
                                  showLabel={false}
                                />
                                <span
                                  className={cn(
                                    "font-semibold",
                                    contract.risk_score <= 30
                                      ? "text-emerald-600"
                                      : contract.risk_score <= 60
                                      ? "text-amber-600"
                                      : "text-red-600"
                                  )}
                                >
                                  {contract.risk_score}
                                </span>
                              </div>
                            ) : (
                              <span className="text-muted-foreground">—</span>
                            )}
                          </td>
                          <td className="py-4 px-4 text-muted-foreground">
                            {new Date(contract.created_at).toLocaleDateString(
                              "en-AU",
                              {
                                day: "numeric",
                                month: "short",
                                year: "numeric",
                              }
                            )}
                          </td>
                          <td className="py-4 px-4 text-right">
                            {contract.status === "completed" ? (
                              <Link href={`/report?id=${contract.id}`}>
                                <Button variant="ghost" size="sm">
                                  View Report
                                </Button>
                              </Link>
                            ) : contract.status === "processing" ? (
                              <Link href="/processing">
                                <Button variant="ghost" size="sm">
                                  View Progress
                                </Button>
                              </Link>
                            ) : (
                              <Button variant="ghost" size="sm" disabled>
                                Waiting
                              </Button>
                            )}
                          </td>
                        </motion.tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>
          </motion.div>

          {/* Empty State (if no contracts) */}
          {contracts.length === 0 && (
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              className="text-center py-20"
            >
              <div className="w-20 h-20 rounded-2xl bg-muted flex items-center justify-center mx-auto mb-6">
                <FileText className="w-10 h-10 text-muted-foreground" />
              </div>
              <h2 className="text-2xl font-semibold mb-2">No contracts yet</h2>
              <p className="text-muted-foreground mb-6">
                Upload your first contract to get started
              </p>
              <Link href="/upload">
                <Button>Upload Contract</Button>
              </Link>
            </motion.div>
          )}
        </div>
      </main>
    </div>
  );
}
