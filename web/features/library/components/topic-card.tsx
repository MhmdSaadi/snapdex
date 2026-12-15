"use client"

import { useState } from "react"
import {
  RiArrowDownSLine,
  RiEyeLine,
  RiEyeOffLine,
  RiFolderLine,
} from "@remixicon/react"
import { cn } from "cn"

import { generateSummaryAction } from "@/features/library/actions"
import { TopicGallery } from "@/features/library/components/topic-gallery"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardHeader,
} from "@/components/ui/card"
import { Separator } from "@/components/ui/separator"
import { Spinner } from "@/components/ui/spinner"
import {
  ToggleGroup,
  ToggleGroupItem,
} from "@/components/ui/toggle-group"
import { pluralize } from "@/lib/format"
import type { SummaryLevel, Topic } from "@/features/library/types"

const summaryLevels = [
  { value: "short", label: "Very short" },
  { value: "medium", label: "Medium" },
  { value: "normal", label: "Normal" },
] as const

type DetailLevel = Exclude<SummaryLevel, "short">

type SummaryRequestState = {
  loading?: boolean
  error?: string
}

export function TopicCard({
  topic,
  hideImages = true,
}: {
  topic: Topic
  hideImages?: boolean
}) {
  const [open, setOpen] = useState(false)
  const [level, setLevel] = useState<SummaryLevel>("short")
  const [cardHidden, setCardHidden] = useState<boolean | null>(null)
  const [summaries, setSummaries] = useState<
    Partial<Record<SummaryLevel, string>>
  >({})
  const [summaryState, setSummaryState] = useState<
    Partial<Record<SummaryLevel, SummaryRequestState>>
  >({})
  const hidden = cardHidden ?? hideImages
  const shotCount = topic.shots.length

  function storedSummary(target: SummaryLevel) {
    if (target === "short") {
      return topic.summaryShort
    }
    if (target === "medium") {
      return topic.summaryMedium
    }
    return topic.summary
  }

  async function requestSummary(target: DetailLevel) {
    if (summaries[target] || storedSummary(target)) {
      return
    }
    if (summaryState[target]?.loading) {
      return
    }
    setSummaryState((current) => ({
      ...current,
      [target]: { loading: true },
    }))
    const result = await generateSummaryAction(topic.id, target)
    if (result.ok) {
      setSummaries((current) => ({ ...current, [target]: result.summary }))
      setSummaryState((current) => ({
        ...current,
        [target]: { loading: false },
      }))
    } else {
      setSummaryState((current) => ({
        ...current,
        [target]: { loading: false, error: result.message },
      }))
    }
  }

  function changeLevel(next: SummaryLevel) {
    setLevel(next)
    if (next !== "short") {
      void requestSummary(next)
    }
  }

  const summary = summaries[level] ?? storedSummary(level)
  const currentState = summaryState[level]
  const preview =
    topic.summaryShort || topic.summaryMedium || topic.summary

  return (
    <Card className="h-full min-w-0 gap-0 py-0 transition-shadow duration-300 hover:shadow-md">
      {open && !hidden && (
        <>
          <TopicGallery
            topic={topic.topic}
            category={topic.category}
            shots={topic.shots}
          />
          <Separator />
        </>
      )}
      <CardHeader className="gap-2 px-5 pt-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <Badge variant="secondary">
            <RiFolderLine aria-hidden="true" />
            {topic.category}
          </Badge>
          <span className="text-[10px] font-semibold tracking-[0.18em] text-muted-foreground uppercase tabular-nums">
            {shotCount} {pluralize(shotCount, "shot")}
          </span>
        </div>
        <button
          type="button"
          onClick={() => setOpen((current) => !current)}
          aria-expanded={open}
          className="group/title flex w-full items-start justify-between gap-3 text-left outline-none focus-visible:ring-2 focus-visible:ring-ring/40"
        >
          <span className="font-heading text-lg leading-snug font-semibold text-foreground">
            {topic.topic}
          </span>
          <RiArrowDownSLine
            className={cn(
              "mt-0.5 size-4 shrink-0 text-muted-foreground transition-transform duration-200",
              open && "rotate-180"
            )}
            aria-hidden="true"
          />
        </button>
      </CardHeader>
      <CardContent className="flex flex-1 flex-col gap-4 px-5 pt-2 pb-4">
        {!open ? (
          <p className="line-clamp-2 text-sm leading-relaxed text-foreground/85">
            {preview ?? (
              <span className="text-muted-foreground italic">
                Notes are still being prepared for this topic.
              </span>
            )}
          </p>
        ) : (
          <>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <ToggleGroup
                aria-label="Summary length"
                variant="outline"
                size="sm"
                spacing={1}
                deselectable={false}
                value={[level]}
                onValueChange={(next) => {
                  const value = next[0]
                  if (
                    value === "short" ||
                    value === "medium" ||
                    value === "normal"
                  ) {
                    changeLevel(value)
                  }
                }}
                className="self-start"
              >
                {summaryLevels.map((option) => (
                  <ToggleGroupItem
                    key={option.value}
                    value={option.value}
                    className="px-2.5 text-[10px]"
                  >
                    {option.label}
                  </ToggleGroupItem>
                ))}
              </ToggleGroup>
              <Button
                type="button"
                variant="ghost"
                size="icon-xs"
                aria-label={hidden ? "Show images" : "Hide images"}
                aria-pressed={!hidden}
                title={hidden ? "Show images" : "Hide images"}
                onClick={() => setCardHidden(!hidden)}
              >
                {hidden ? <RiEyeOffLine /> : <RiEyeLine />}
              </Button>
            </div>
            {level !== "short" && currentState?.loading ? (
              <p className="flex items-center gap-2 text-sm leading-relaxed text-muted-foreground">
                <Spinner aria-hidden="true" />
                Preparing {level} summary from your screenshots…
              </p>
            ) : level !== "short" && currentState?.error ? (
              <div className="flex flex-col items-start gap-2">
                <p className="text-sm leading-relaxed text-destructive">
                  {currentState.error}
                </p>
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={() => {
                    void requestSummary(level)
                  }}
                >
                  Try again
                </Button>
              </div>
            ) : summary ? (
              <p className="text-sm leading-relaxed text-foreground/85">
                {summary}
              </p>
            ) : (
              <p className="text-sm leading-relaxed text-muted-foreground italic">
                Notes are still being prepared for this topic.
              </p>
            )}
            {topic.benefits.length > 0 && (
              <div className="flex flex-col gap-3">
                <Separator />
                <p className="text-[10px] font-semibold tracking-[0.2em] text-muted-foreground uppercase">
                  Benefits
                </p>
                <ul className="flex flex-col gap-2.5">
                  {topic.benefits.map((benefit) => (
                    <li
                      key={benefit}
                      className="flex gap-2.5 text-sm leading-relaxed text-foreground/90"
                    >
                      <span
                        className="mt-2 size-1.5 shrink-0 bg-foreground/45"
                        aria-hidden="true"
                      />
                      <span>{benefit}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
            {topic.items.length > 0 && (
              <div className="flex flex-col gap-3">
                <Separator />
                <p className="text-[10px] font-semibold tracking-[0.2em] text-muted-foreground uppercase">
                  Key notes
                </p>
                <ul className="flex flex-col gap-2.5">
                  {topic.items.map((item) => (
                    <li
                      key={item}
                      className="flex gap-2.5 text-sm leading-relaxed text-foreground/90"
                    >
                      <span
                        className="mt-2 size-1.5 shrink-0 bg-foreground/45"
                        aria-hidden="true"
                      />
                      <span>{item}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </>
        )}
      </CardContent>
    </Card>
  )
}
