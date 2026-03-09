"use client";

import { PaymentRequired } from "@/components/payment/PaymentRequired";
import { Header } from "@/components/shared/Header";

export default function PaymentPage() {
  return (
    <div className="min-h-screen flex flex-col">
      <Header />

      <main className="flex-1 pt-32 pb-20 px-6">
        <PaymentRequired />
      </main>
    </div>
  );
}
