"use client";

import { motion } from "framer-motion";
import { AlertTriangle, CheckCircle2, Info, Shield } from "lucide-react";
import { cn } from "@/lib/utils";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { Risk } from "@/lib/api";

interface ReportCardProps {
  risk: Risk;
  index: number;
}

export function ReportCard({ risk, index }: ReportCardProps) {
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

  const config = severityConfig[risk.severity];
  const Icon = config.icon;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{
        duration: 0.4,
        delay: index * 0.1,
        ease: "easeOut",
      }}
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
                <CardTitle className="text-lg">{risk.title}</CardTitle>
                <p className="text-sm text-muted-foreground">{risk.category}</p>
              </div>
            </div>
            <span
              className={cn(
                "px-3 py-1 rounded-full text-xs font-medium capitalize",
                config.badge
              )}
            >
              {risk.severity}
            </span>
          </div>
        </CardHeader>

        <CardContent className="space-y-4">
          <div>
            <p className="text-sm font-medium mb-1">Issue</p>
            <p className="text-sm text-muted-foreground leading-relaxed">
              {risk.description}
            </p>
          </div>

          <div className="pt-3 border-t border-border/50">
            <div className="flex items-start gap-2">
              <Info className="w-4 h-4 mt-0.5 text-primary shrink-0" />
              <div>
                <p className="text-sm font-medium mb-1">Recommendation</p>
                <p className="text-sm text-muted-foreground leading-relaxed">
                  {risk.recommendation}
                </p>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  );
}
