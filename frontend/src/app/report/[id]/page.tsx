import { Metadata } from "next";
import { notFound } from "next/navigation";
import PublicReportClient from "./client";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// Generate SEO metadata for the report
export async function generateMetadata({
  params,
}: {
  params: { id: string };
}): Promise<Metadata> {
  try {
    const response = await fetch(
      `${API_URL}/api/v1/public/report/${params.id}`,
      {
        next: { revalidate: 3600 }, // Cache for 1 hour
      }
    );

    if (!response.ok) {
      return {
        title: "Report Not Found - ContractCheck AI",
      };
    }

    const report = await response.json();

    // Truncate summary for meta description
    const metaDescription = report.summary?.substring(0, 160) || 
      "Property contract analysis report";

    return {
      title: `${report.property_address} - Contract Analysis Report | ContractCheck AI`,
      description: metaDescription,
      keywords: [
        "property contract",
        "contract analysis",
        report.property_address,
        "risk assessment",
        "conveyancing",
        "Australia",
        "property inspection",
        "contract review",
      ],
      openGraph: {
        title: `${report.property_address} - Contract Analysis`,
        description: `Risk Score: ${report.risk_score}/100. ${metaDescription}`,
        type: "website",
        locale: "en_AU",
        siteName: "ContractCheck AI",
        images: [
          {
            url: `/api/og?address=${encodeURIComponent(report.property_address)}&score=${report.risk_score}`,
            width: 1200,
            height: 630,
            alt: `Contract Analysis for ${report.property_address}`,
          },
        ],
      },
      twitter: {
        card: "summary_large_image",
        title: `${report.property_address} - Contract Analysis`,
        description: `Risk Score: ${report.risk_score}/100`,
        images: [`/api/og?address=${encodeURIComponent(report.property_address)}&score=${report.risk_score}`],
      },
      alternates: {
        canonical: `https://contractcheck.ai/report/${params.id}`,
      },
      robots: {
        index: true,
        follow: true,
        googleBot: {
          index: true,
          follow: true,
          "max-video-preview": -1,
          "max-image-preview": "large",
          "max-snippet": -1,
        },
      },
    };
  } catch (error) {
    return {
      title: "Contract Analysis Report | ContractCheck AI",
    };
  }
}

// Server Component - handles SEO and initial data fetch
export default async function PublicReportPage({
  params,
}: {
  params: { id: string };
}) {
  let report = null;
  let error = null;

  try {
    const response = await fetch(
      `${API_URL}/api/v1/public/report/${params.id}`,
      {
        next: { revalidate: 3600 }, // Cache for 1 hour
      }
    );

    if (!response.ok) {
      if (response.status === 404) {
        notFound();
      }
      error = "Unable to load report";
    } else {
      report = await response.json();
    }
  } catch (e) {
    error = "Failed to connect to server";
  }

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-semibold mb-4">Error Loading Report</h1>
          <p className="text-muted-foreground">{error}</p>
        </div>
      </div>
    );
  }

  if (!report) {
    notFound();
  }

  // Generate JSON-LD structured data for SEO
  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "Report",
    name: `Property Contract Analysis - ${report.property_address}`,
    description: report.summary,
    datePublished: report.created_at,
    author: {
      "@type": "Organization",
      name: "ContractCheck AI",
      url: "https://contractcheck.ai",
    },
    about: {
      "@type": "RealEstateListing",
      address: {
        "@type": "PostalAddress",
        streetAddress: report.property_address,
        addressCountry: "AU",
      },
    },
    mainEntity: {
      "@type": "PropertyValue",
      name: "Risk Score",
      value: report.risk_score,
      maxValue: 100,
      minValue: 0,
    },
    publisher: {
      "@type": "Organization",
      name: "ContractCheck AI",
      url: "https://contractcheck.ai",
    },
  };

  return (
    <>
      {/* JSON-LD Structured Data for SEO */}
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />
      
      <PublicReportClient report={report} />
    </>
  );
}
