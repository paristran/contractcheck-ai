"use client";

import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

interface RiskScoreComponentProps {
  score: number; // 0-100
  size?: "sm" | "md" | "lg";
  showLabel?: boolean;
}

export function RiskScoreComponent({
  score,
  size = "lg",
  showLabel = true,
}: RiskScoreComponentProps) {
  const getRiskLevel = (score: number) => {
    if (score <= 30) return { label: "Low Risk", color: "emerald" };
    if (score <= 60) return { label: "Medium Risk", color: "amber" };
    return { label: "High Risk", color: "red" };
  };

  const risk = getRiskLevel(score);

  const sizeClasses = {
    sm: { container: "w-24 h-24", text: "text-2xl", subtext: "text-xs" },
    md: { container: "w-32 h-32", text: "text-3xl", subtext: "text-sm" },
    lg: { container: "w-48 h-48", text: "text-5xl", subtext: "text-base" },
  };

  const colorClasses = {
    emerald: {
      bg: "bg-emerald-50",
      stroke: "stroke-emerald-500",
      text: "text-emerald-600",
      glow: "drop-shadow-emerald-500/20",
    },
    amber: {
      bg: "bg-amber-50",
      stroke: "stroke-amber-500",
      text: "text-amber-600",
      glow: "drop-shadow-amber-500/20",
    },
    red: {
      bg: "bg-red-50",
      stroke: "stroke-red-500",
      text: "text-red-600",
      glow: "drop-shadow-red-500/20",
    },
  };

  const colors = colorClasses[risk.color as keyof typeof colorClasses];
  const sizes = sizeClasses[size];

  // SVG circle properties
  const strokeWidth = size === "lg" ? 8 : size === "md" ? 6 : 4;
  const radius = 45;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (score / 100) * circumference;

  return (
    <div className="flex flex-col items-center">
      <motion.div
        initial={{ scale: 0.8, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{
          type: "spring",
          stiffness: 200,
          damping: 20,
          delay: 0.2,
        }}
        className={cn(
          "relative rounded-full flex items-center justify-center",
          sizes.container,
          colors.bg,
          "drop-shadow-lg",
          colors.glow
        )}
      >
        {/* Background circle */}
        <svg
          className="absolute inset-0 w-full h-full -rotate-90"
          viewBox="0 0 100 100"
        >
          <circle
            cx="50"
            cy="50"
            r={radius}
            fill="none"
            stroke="currentColor"
            strokeWidth={strokeWidth}
            className="text-muted/20"
          />
        </svg>

        {/* Progress circle */}
        <svg
          className="absolute inset-0 w-full h-full -rotate-90"
          viewBox="0 0 100 100"
        >
          <motion.circle
            cx="50"
            cy="50"
            r={radius}
            fill="none"
            strokeWidth={strokeWidth}
            strokeLinecap="round"
            className={colors.stroke}
            style={{
              strokeDasharray: circumference,
              strokeDashoffset: circumference,
            }}
            animate={{
              strokeDashoffset: offset,
            }}
            transition={{
              duration: 1.5,
              ease: "easeOut",
              delay: 0.3,
            }}
          />
        </svg>

        {/* Score text */}
        <motion.div
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          transition={{
            type: "spring",
            stiffness: 300,
            damping: 20,
            delay: 0.5,
          }}
          className="flex flex-col items-center"
        >
          <span className={cn("font-bold", sizes.text, colors.text)}>
            {score}
          </span>
          <span className={cn("text-muted-foreground", sizes.subtext)}>
            / 100
          </span>
        </motion.div>
      </motion.div>

      {showLabel && (
        <motion.p
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.7 }}
          className={cn("mt-4 font-medium", colors.text)}
        >
          {risk.label}
        </motion.p>
      )}
    </div>
  );
}
