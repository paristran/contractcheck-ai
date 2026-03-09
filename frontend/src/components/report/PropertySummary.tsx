"use client";

import { motion } from "framer-motion";
import { MapPin, DollarSign, Calendar, Home, Percent } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { FinancialTerms } from "@/lib/api";

interface PropertySummaryProps {
  address: string;
  financialTerms: FinancialTerms;
}

export function PropertySummary({ address, financialTerms }: PropertySummaryProps) {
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

  const items = [
    {
      icon: MapPin,
      label: "Property Address",
      value: address,
      highlight: true,
    },
    {
      icon: DollarSign,
      label: "Purchase Price",
      value: formatCurrency(financialTerms.purchase_price),
      highlight: true,
    },
    {
      icon: Percent,
      label: "Deposit",
      value: `${formatCurrency(financialTerms.deposit_amount)} (${financialTerms.deposit_percentage}%)`,
    },
    {
      icon: Calendar,
      label: "Settlement Period",
      value: `${financialTerms.settlement_period} days`,
    },
    {
      icon: Home,
      label: "Settlement Date",
      value: formatDate(financialTerms.settlement_date),
    },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <Card className="border-2 border-primary/10 bg-gradient-to-br from-primary/5 to-transparent">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Home className="w-5 h-5 text-primary" />
            Property Summary
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid gap-4">
            {items.map((item, index) => {
              const Icon = item.icon;
              return (
                <motion.div
                  key={item.label}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.1 }}
                  className="flex items-start gap-4"
                >
                  <div className="w-10 h-10 rounded-xl bg-background flex items-center justify-center shrink-0 shadow-sm">
                    <Icon className="w-5 h-5 text-muted-foreground" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm text-muted-foreground">{item.label}</p>
                    <p
                      className={`font-medium truncate ${
                        item.highlight ? "text-lg" : "text-base"
                      }`}
                    >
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
  );
}
