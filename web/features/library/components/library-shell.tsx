"use client"

import { useState } from "react"
import {
  RiErrorWarningLine,
  RiEyeLine,
  RiEyeOffLine,
  RiFolderOpenLine,
  RiImageLine,
  RiMenuLine,
  RiSearchLine,
  RiCloseLine,
} from "@remixicon/react"

import { Brand } from "@/features/library/components/brand"
import { CategoryNav } from "@/features/library/components/category-nav"
import {
  ScanButton,
  ScanRefresher,
} from "@/features/library/components/scan-controls"
import { SettingsDialog } from "@/features/library/components/settings-dialog"
import { StatCard } from "@/features/library/components/stat-card"
import { ThemeToggle } from "@/features/library/components/theme-toggle"
import { TopicCard } from "@/features/library/components/topic-card"
import { useHideImages } from "@/features/library/hooks/use-hide-images"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Button } from "@/components/ui/button"
import {
  Empty,
  EmptyContent,
  EmptyDescription,
  EmptyHeader,
  EmptyMedia,
  EmptyTitle,
} from "@/components/ui/empty"
import {
  InputGroup,
  InputGroupAddon,
  InputGroupButton,
  InputGroupInput,
} from "@/components/ui/input-group"
import { Separator } from "@/components/ui/separator"
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetFooter,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet"
import { Spinner } from "@/components/ui/spinner"
import { formatHours, formatLastRun, pluralize } from "@/lib/format"
import type { AISettings, Overview } from "@/features/library/types"

export function LibraryShell({
  data,
  aiSettings,
}: {
  data: Overview
  aiSettings: AISettings
}) {
  const [category, setCategory] = useState("")
  const [query, setQuery] = useState("")
  const [mobileNavOpen, setMobileNavOpen] = useState(false)
  const { hideImages, toggleImages } = useHideImages()

  const activeCategory = data.categories.some((item) => item.name === category)
    ? category
    : ""
  const normalizedQuery = query.trim().toLowerCase()
  const isLibraryEmpty = data.topics.length === 0

  const visibleTopics = data.topics.filter((topic) => {
    if (activeCategory && topic.category !== activeCategory) {
      return false
    }
    if (!normalizedQuery) {
      return true
    }
    return [
      topic.topic,
      topic.category,
      topic.summary ?? "",
      topic.summaryShort ?? "",
      topic.summaryMedium ?? "",
      ...topic.benefits,
      ...topic.items,
      ...topic.shots.flatMap((shot) => [
        shot.title,
        shot.purpose,
        shot.benefit,
      ]),
    ]
      .join("\n")
      .toLowerCase()
      .includes(normalizedQuery)
  })

  const visibleShots = visibleTopics.reduce(
    (total, topic) => total + topic.shots.length,
    0
  )
  const lastRun = formatLastRun(data.lastRun)
  const hoursLabel = formatHours(data.hours)

  function selectCategory(next: string) {
    setCategory(next)
    setMobileNavOpen(false)
  }

  function clearFilters() {
    setCategory("")
    setQuery("")
    setMobileNavOpen(false)
  }

  return (
    <div className="min-h-svh lg:grid lg:grid-cols-[17rem_minmax(0,1fr)]">
      <ScanRefresher scanning={data.scanning} />

      <aside className="sticky top-0 hidden h-svh flex-col gap-8 overflow-y-auto border-r border-sidebar-border bg-sidebar px-6 py-7 lg:flex">
        <Brand onClick={clearFilters} />
        <CategoryNav
          categories={data.categories}
          activeCategory={activeCategory}
          totalTopics={data.stats.topics}
          onSelect={selectCategory}
        />
        <div className="mt-auto flex flex-col gap-5">
          <Separator />
          <div className="flex items-start gap-3">
            <RiFolderOpenLine
              className="mt-0.5 size-4 shrink-0 text-muted-foreground"
              aria-hidden="true"
            />
            <p className="text-xs leading-relaxed text-muted-foreground">
              New screenshots are picked up from your folder on each scan.
            </p>
          </div>
          <div className="flex items-center justify-between gap-3">
            <span className="text-[10px] font-semibold tracking-[0.2em] text-muted-foreground uppercase">
              Appearance
            </span>
            <ThemeToggle />
          </div>
        </div>
      </aside>

      <div className="flex min-w-0 flex-col">
        <header className="sticky top-0 z-30 flex items-center justify-between gap-3 border-b border-border bg-background/90 px-5 py-3 backdrop-blur supports-[backdrop-filter]:bg-background/80 lg:hidden">
          <Brand onClick={clearFilters} />
          <div className="flex items-center gap-1">
            <ThemeToggle />
            <Sheet open={mobileNavOpen} onOpenChange={setMobileNavOpen}>
              <SheetTrigger
                render={
                  <Button
                    type="button"
                    variant="outline"
                    size="icon-sm"
                    aria-label="Browse categories"
                  />
                }
              >
                <RiMenuLine />
              </SheetTrigger>
              <SheetContent
                side="left"
                className="w-[min(20rem,86vw)] gap-0 bg-sidebar p-0"
              >
                <SheetHeader className="border-b border-sidebar-border px-6 py-6 text-left">
                  <Brand
                    onClick={() => {
                      clearFilters()
                      setMobileNavOpen(false)
                    }}
                  />
                  <SheetTitle className="sr-only">Browse categories</SheetTitle>
                  <SheetDescription className="sr-only">
                    Jump to a category or browse all screenshots.
                  </SheetDescription>
                </SheetHeader>
                <div className="flex-1 overflow-y-auto px-3 py-5">
                  <CategoryNav
                    categories={data.categories}
                    activeCategory={activeCategory}
                    totalTopics={data.stats.topics}
                    onSelect={selectCategory}
                  />
                </div>
                <SheetFooter className="border-t border-sidebar-border px-6 py-4">
                  <p className="text-xs leading-relaxed text-muted-foreground">
                    New screenshots are picked up from your folder on each scan.
                  </p>
                </SheetFooter>
              </SheetContent>
            </Sheet>
          </div>
        </header>

        <main
          id="main-content"
          className="mx-auto flex w-full max-w-[90rem] flex-1 flex-col gap-8 px-5 py-8 sm:px-8 lg:gap-10 lg:px-12 lg:py-12"
        >
          <section className="flex flex-col gap-8">
            <div className="flex flex-col gap-6 xl:flex-row xl:items-start xl:justify-between">
              <div className="flex max-w-3xl flex-col gap-4">
                <p className="flex items-center gap-3 text-[11px] font-semibold tracking-[0.24em] text-muted-foreground uppercase">
                  <span
                    className="h-px w-8 bg-foreground/25"
                    aria-hidden="true"
                  />
                  {activeCategory ? "Category view" : "Personal archive"}
                </p>
                <h1 className="font-heading text-4xl leading-[0.95] font-semibold tracking-tight text-balance uppercase sm:text-5xl xl:text-6xl">
                  {activeCategory || "Screenshot library"}
                </h1>
                <p className="max-w-2xl text-base leading-relaxed text-muted-foreground sm:text-lg">
                  {activeCategory
                    ? `Notes, key details, and screenshots filed under ${activeCategory}.`
                    : "A living index of everything you capture — sorted by topic, distilled into notes, and easy to revisit."}
                </p>
              </div>
              <div className="flex shrink-0 flex-wrap items-center gap-2">
                <Button
                  type="button"
                  variant="outline"
                  onClick={toggleImages}
                  aria-pressed={hideImages}
                >
                  {hideImages ? (
                    <RiEyeOffLine data-icon="inline-start" />
                  ) : (
                    <RiEyeLine data-icon="inline-start" />
                  )}
                  {hideImages ? "Show images" : "Hide images"}
                </Button>
                <SettingsDialog hours={data.hours} aiSettings={aiSettings} />
                <ScanButton scanning={data.scanning} />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3 sm:gap-4 xl:grid-cols-4">
              <StatCard
                label="Topics"
                value={data.stats.topics}
                note="Distinct subjects in your archive"
              />
              <StatCard
                label="Screenshots"
                value={data.stats.shots}
                note="Images read and filed by topic"
              />
              <StatCard
                label="Categories"
                value={data.stats.categories}
                note="Broad areas of focus"
              />
              <StatCard
                label="Last scan"
                value={lastRun ? lastRun.date : "Never"}
                note={
                  lastRun
                    ? `${lastRun.time} UTC · every ${hoursLabel}h`
                    : `Every ${hoursLabel}h · no scans yet`
                }
              />
            </div>
          </section>

          <Separator />

          {data.errors.length > 0 && (
            <Alert variant="destructive">
              <RiErrorWarningLine aria-hidden="true" />
              <AlertTitle>Some screenshots need attention</AlertTitle>
              <AlertDescription>
                <p>
                  The last scan reported {data.errors.length}{" "}
                  {pluralize(data.errors.length, "issue")}. The rest of your
                  library is still available.
                </p>
                <ul className="mt-2 flex max-h-32 flex-col gap-1 overflow-y-auto font-mono text-xs">
                  {data.errors.map((error) => (
                    <li key={error}>{error}</li>
                  ))}
                </ul>
              </AlertDescription>
            </Alert>
          )}

          {isLibraryEmpty ? (
            <Empty className="border border-dashed border-border bg-card/70 px-6 py-16 sm:py-24">
              <EmptyHeader className="max-w-md gap-3">
                <EmptyMedia variant="icon">
                  <RiImageLine aria-hidden="true" />
                </EmptyMedia>
                <EmptyTitle>
                  {data.scanning
                    ? "Scanning your screenshots"
                    : "Your library is waiting"}
                </EmptyTitle>
                <EmptyDescription className="text-sm leading-relaxed">
                  {data.scanning
                    ? "The first scan is running. Topics will appear here as soon as your screenshots are organized."
                    : "Add screenshots to your folder, then press Scan now. Snapdex sorts them into topics and pulls out the details that matter."}
                </EmptyDescription>
              </EmptyHeader>
              {!data.scanning && (
                <EmptyContent>
                  <ScanButton scanning={data.scanning} />
                </EmptyContent>
              )}
            </Empty>
          ) : (
            <section
              aria-labelledby="library-heading"
              className="flex flex-col gap-6"
            >
              {data.scanning && (
                <Alert>
                  <Spinner aria-hidden="true" />
                  <AlertTitle>Scanning your screenshots</AlertTitle>
                  <AlertDescription>
                    New topics and notes will appear here automatically as the
                    scan progresses.
                  </AlertDescription>
                </Alert>
              )}

              <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
                <div className="flex flex-col gap-1.5">
                  <h2
                    id="library-heading"
                    className="font-heading text-[11px] font-semibold tracking-[0.24em] text-muted-foreground uppercase"
                  >
                    The index
                  </h2>
                  <div className="flex flex-wrap items-center gap-3">
                    <p
                      aria-live="polite"
                      className="text-sm text-muted-foreground"
                    >
                      Showing {visibleTopics.length} of {data.topics.length}{" "}
                      {pluralize(data.topics.length, "topic")} · {visibleShots}{" "}
                      {pluralize(visibleShots, "screenshot")}
                    </p>
                    {activeCategory && (
                      <Button
                        type="button"
                        variant="link"
                        size="xs"
                        onClick={() => selectCategory("")}
                        className="px-0"
                      >
                        View all
                      </Button>
                    )}
                  </div>
                </div>

                <div className="w-full lg:max-w-sm">
                  <label htmlFor="library-search" className="sr-only">
                    Search library
                  </label>
                  <InputGroup>
                    <InputGroupAddon>
                      <RiSearchLine aria-hidden="true" />
                    </InputGroupAddon>
                    <InputGroupInput
                      id="library-search"
                      type="search"
                      value={query}
                      onChange={(event) => setQuery(event.target.value)}
                      placeholder="Search topics, notes, and titles…"
                      autoComplete="off"
                      className="[&::-webkit-search-cancel-button]:appearance-none"
                    />
                    {query && (
                      <InputGroupAddon align="inline-end">
                        <InputGroupButton
                          size="icon-xs"
                          aria-label="Clear search"
                          onClick={() => setQuery("")}
                        >
                          <RiCloseLine />
                        </InputGroupButton>
                      </InputGroupAddon>
                    )}
                  </InputGroup>
                </div>
              </div>

              {visibleTopics.length === 0 ? (
                <Empty className="border border-dashed border-border bg-card/70 px-6 py-16">
                  <EmptyHeader className="max-w-md gap-3">
                    <EmptyMedia variant="icon">
                      <RiSearchLine aria-hidden="true" />
                    </EmptyMedia>
                    <EmptyTitle>No matching topics</EmptyTitle>
                    <EmptyDescription className="text-sm leading-relaxed">
                      Try a broader phrase or clear your filters to browse the
                      entire library again.
                    </EmptyDescription>
                  </EmptyHeader>
                  <EmptyContent>
                    <Button
                      type="button"
                      variant="outline"
                      onClick={clearFilters}
                    >
                      Clear filters
                    </Button>
                  </EmptyContent>
                </Empty>
              ) : (
                <div className="grid grid-cols-1 gap-5 md:grid-cols-2 xl:grid-cols-3 xl:gap-6">
                  {visibleTopics.map((topic) => (
                    <TopicCard
                      key={topic.id}
                      topic={topic}
                      hideImages={hideImages}
                    />
                  ))}
                </div>
              )}
            </section>
          )}
        </main>
      </div>
    </div>
  )
}
