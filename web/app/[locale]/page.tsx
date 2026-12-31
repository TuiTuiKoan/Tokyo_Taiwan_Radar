import { getTranslations } from "next-intl/server";
import { type Locale, getEventName } from "@/lib/types";
import FilterBar from "@/components/FilterBar";
import ListScrollManager from "@/components/ListScrollManager";
import EventListClient from "@/components/EventListClient";
import EventShelf from "@/components/EventShelf";
import { EventFilterProvider } from "@/components/EventFilterContext";
import { buildInitialFilters } from "@/lib/eventFilter";
import { FloatingShapes } from "@/lib/design/FloatingShapes";
import { MascotAvatar } from "@/lib/design";
import Link from "next/link";
import AnnouncementCard from "@/components/AnnouncementCard";
import { Suspense } from "react";
import AccountPortalButton from "@/components/AccountPortalButton";
import { serializeJsonLd } from "@/lib/security/jsonLd";
import { getHomeData } from "@/lib/homeEvents.server";

// Attribution required: "Powered by Yahoo! JAPAN" footer when map is visible
// See: https://developer.yahoo.co.jp/webapi/map/openlocalplatform/v1/geocoder.html

interface PageProps {
  params: Promise<{ locale: Locale }>;
  searchParams: Promise<{
    q?: string;
    category?: string;
    from?: string;
    to?: string;
    paid?: string;
    timeMode?: string;
    location?: string;
    city?: string;
  }>;
}

export default async function HomePage({ params, searchParams }: PageProps) {
  const { locale } = await params;
  // Reading searchParams makes this route dynamic, so a route-level
  // `revalidate` would do nothing here; getHomeData() caches the data instead.
  // Filtering itself still runs client-side in <EventListClient> / <FilterBar>.
  const sp = await searchParams;
  const tAnn = await getTranslations("announcements");
  const tHome = await getTranslations("home");

  // Cached per dataset in lib/homeEvents.server.ts, not per URL. Ended events
  // are only loaded for the "all" / "past" time modes.
  const {
    events,
    parentMap,
    announcements: featuredAnnouncements,
  } = await getHomeData(sp.timeMode);

  const base = process.env.NEXT_PUBLIC_SITE_URL ?? "https://tokyotaiwanradar.com";

  // ItemList JSON-LD — always emit the first 20 events of the cached
  // (unfiltered) payload. Filtering now happens client-side and would
  // produce different lists per visitor, so the SEO surface is the
  // unfiltered view.
  const itemListLd =
    events.length > 0
      ? {
          "@context": "https://schema.org",
          "@type": "ItemList",
          url: `${base}/${locale}`,
          itemListElement: events.slice(0, 20).map((e, i) => ({
            "@type": "ListItem",
            position: i + 1,
            url: `${base}/${locale}/events/${e.id}`,
            name: getEventName(e, locale) ?? e.name_ja ?? undefined,
          })),
        }
      : null;

  return (
    <div>
      <FloatingShapes />
      {itemListLd && (
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: serializeJsonLd(itemListLd) }}
        />
      )}

      {/* Brand intro / SEO content — Lianbu mascot hero */}
      <section className="mt-6 mb-8 relative grid gap-6 md:grid-cols-[300px_1fr] items-start text-center md:text-left">
        <div className="relative inline-flex flex-col items-center mx-auto md:mx-0 shrink-0">
          <MascotAvatar variant="inline" size={300} antennaFlowAnimation />
          <div
            className="absolute bottom-1 right-[50px] px-3 py-1.5 bg-paper border-2 text-[10px] font-display font-black tracking-widest text-[#3A261F] dark:text-fg-muted -rotate-6 text-center z-10"
            style={{ borderColor: "var(--color-mocha, #3A261F)" }}
          >
            Lianbu
          </div>
        </div>

        <div className="w-full flex flex-col items-center md:items-start text-center md:text-left mx-auto md:mx-0 md:pt-[36px]">
          <h1 className="font-display font-black text-[#3A261F] dark:text-fg leading-tight text-3xl tracking-tight">
            <span className="block">{tHome("heroLine1")}</span>
            <span className="block">{tHome("heroLine2")}</span>
            <span className="block">{tHome("heroLine3")}</span>
            <span className="block text-mascot-red">{tHome("heroLine4")}</span>
          </h1>

          <div className="mt-3 mb-1 inline-flex items-center px-3 py-1 rounded bg-[#C4E86F]/40 text-[#1F5E2B] dark:bg-green-900/30 dark:text-green-300 text-[10px] sm:text-xs font-bold whitespace-nowrap">
            {tHome("statHero")}
          </div>

          <p className="mt-3 text-[12px] leading-relaxed text-fg-muted max-w-xl">
            {tHome("heroPara")}
          </p>

          <div className="mt-4 flex flex-wrap items-center gap-3 justify-center md:justify-start w-full">
            <a
              href="https://line.me/R/ti/p/@769qbdkq"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-white text-xs font-semibold shadow-sm hover:opacity-90"
              style={{ background: "#06C755" }}
            >
              <span
                className="w-3.5 h-3.5 rounded-sm bg-white text-[9px] leading-[14px] text-center font-black"
                style={{ color: "#06C755" }}
              >
                L
              </span>
              {tHome("lineCta")}
            </a>
            <AccountPortalButton locale={locale} />
          </div>
        </div>
      </section>

      {/* Featured announcements strip */}
      {featuredAnnouncements.length > 0 && (
        <section className="mt-6 mb-8 space-y-3">
          <div className="flex items-baseline gap-3">
            <h2 className="font-display font-bold text-[#3A261F] dark:text-fg text-xl">
              📌 {tAnn("featuredStrip")}
            </h2>
            <Link
              href={`/${locale}/announcements`}
              className="text-xs text-mascot-pink-deep hover:underline shrink-0"
            >
              {tAnn("viewAll")} →
            </Link>
          </div>
          <div className="flex gap-3 overflow-x-auto pb-1">
            {featuredAnnouncements.slice(0, 5).map((ann) => (
              <AnnouncementCard key={ann.id} announcement={ann} locale={locale} />
            ))}
          </div>
        </section>
      )}

      <EventFilterProvider
        initialFilters={buildInitialFilters(
          new URLSearchParams(
            Object.entries(sp)
              .flatMap(([key, value]) => (value ? [[key, value]] : [])),
          ),
        )}
      >
        <FilterBar locale={locale} currentFilters={{ ...sp, city: sp.city ?? "" }} />
        <Suspense fallback={null}>
          <ListScrollManager />
        </Suspense>

        <Suspense fallback={null}>
          <EventShelf events={events} locale={locale} />
        </Suspense>

        <Suspense fallback={null}>
          <EventListClient events={events} parentMap={parentMap} locale={locale} />
        </Suspense>
      </EventFilterProvider>
    </div>
  );
}
