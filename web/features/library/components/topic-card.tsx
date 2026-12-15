"use client"

import { useState } from "react"
import { useRouter } from "next/navigation"
import {
  RiArrowDownSLine,
  RiDeleteBinLine,
  RiEyeLine,
  RiEyeOffLine,
  RiFolderLine,
} from "@remixicon/react"
import { cn } from "cn"

import {
  deleteTopicAction,
  generateSummaryAction,
} from "@/features/library/actions"
import { TopicGallery } from "@/features/library/components/topic-gallery"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader } from "@/components/ui/card"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { Separator } from "@/components/ui/separator"
import { Spinner } from "@/components/ui/spinner"
import { toast } from "@/components/ui/toast"
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group"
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
  const [deleteAfter, setDeleteAfter] = useState(false)
  const [confirmLevel, setConfirmLevel] = useState<DetailLevel | null>(null)
  const [localImagesDeleted, setLocalImagesDeleted] = useState(false)
  const [deleteOpen, setDeleteOpen] = useState(false)
  const [deleteImages, setDeleteImages] = useState(false)
  const [deleteError, setDeleteError] = useState<string | null>(null)
  const [deleting, setDeleting] = useState(false)
  const router = useRouter()
  const hidden = cardHidden ?? hideImages
  const imagesDeleted = topic.imagesDeleted || localImagesDeleted
  const shotCount = topic.shots.length

  function handleDeleteOpenChange(nextOpen: boolean) {
    setDeleteOpen(nextOpen)
    if (nextOpen) {
      setDeleteImages(false)
      setDeleteError(null)
    }
  }

  async function confirmDelete() {
    if (deleting) {
      return
    }
    setDeleting(true)
    setDeleteError(null)
    const result = await deleteTopicAction(topic.id, deleteImages)
    setDeleting(false)
    if (!result.ok) {
      setDeleteError(result.message ?? "Couldn't delete this topic.")
      return
    }
    setDeleteOpen(false)
    toast.success(result.message ?? "Topic deleted.")
    router.refresh()
  }

  function storedSummary(target: SummaryLevel) {
    if (target === "short") {
      return topic.summaryShort
    }
    if (target === "medium") {
      return topic.summaryMedium
    }
    return topic.summary
  }

  async function requestSummary(
    target: DetailLevel,
    shouldDeleteImages: boolean
  ) {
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
    const result = await generateSummaryAction(
      topic.id,
      target,
      shouldDeleteImages
    )
    if (result.ok) {
      setSummaries((current) => ({ ...current, [target]: result.summary }))
      setSummaryState((current) => ({
        ...current,
        [target]: { loading: false },
      }))
      if (result.imagesDeleted) {
        setLocalImagesDeleted(true)
        setDeleteAfter(false)
        toast.success("Summary ready", {
          description:
            result.deletedImages > 0
              ? `${result.deletedImages} original ${pluralize(result.deletedImages, "image")} removed after saving the summary.`
              : "Original images removed after saving the summary.",
        })
        router.refresh()
      }
    } else {
      setSummaryState((current) => ({
        ...current,
        [target]: { loading: false, error: result.message },
      }))
    }
  }

  function handleGenerateClick(target: DetailLevel) {
    if (deleteAfter && shotCount > 0 && !imagesDeleted) {
      setConfirmLevel(target)
      return
    }
    void requestSummary(target, false)
  }

  function changeLevel(next: SummaryLevel) {
    setLevel(next)
  }

  const summary = summaries[level] ?? storedSummary(level)
  const currentState = summaryState[level]
  const preview = topic.summaryShort || topic.summaryMedium || topic.summary
  const canDeleteImages = !imagesDeleted && shotCount > 0

  return (
    <Card className="h-full min-w-0 gap-0 py-0 transition-shadow duration-300 hover:shadow-md">
      {open && !hidden && !imagesDeleted && shotCount > 0 && (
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
          <div className="flex items-center gap-1">
            <span className="text-[10px] font-semibold tracking-[0.18em] text-muted-foreground uppercase tabular-nums">
              {shotCount} {pluralize(shotCount, "shot")}
            </span>
            <Button
              type="button"
              variant="ghost"
              size="icon-xs"
              aria-label={`Delete ${topic.topic}`}
              title="Delete topic"
              onClick={() => handleDeleteOpenChange(true)}
            >
              <RiDeleteBinLine />
            </Button>
          </div>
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
            {imagesDeleted && (
              <p className="border border-border bg-muted/30 px-3 py-2 text-xs leading-relaxed text-muted-foreground">
                Images were removed after summary generation. The written notes
                remain in your library.
              </p>
            )}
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
                  onClick={() => handleGenerateClick(level)}
                >
                  Try again
                </Button>
              </div>
            ) : summary ? (
              <p className="text-sm leading-relaxed text-foreground/85">
                {summary}
              </p>
            ) : level !== "short" ? (
              <div className="flex flex-col gap-3 border border-border bg-muted/30 p-3">
                <p className="text-xs leading-relaxed text-muted-foreground">
                  {canDeleteImages
                    ? `No ${level} summary yet. Snapdex will review all ${shotCount} ${pluralize(shotCount, "screenshot")} before writing it.`
                    : `No ${level} summary yet. Generate it from the saved topic notes.`}
                </p>
                {canDeleteImages && (
                  <>
                    <label className="flex cursor-pointer items-start gap-3">
                      <input
                        type="checkbox"
                        checked={deleteAfter}
                        onChange={(event) =>
                          setDeleteAfter(event.target.checked)
                        }
                        className="mt-0.5 size-4 accent-destructive"
                      />
                      <span className="flex flex-col gap-1">
                        <span className="text-sm font-medium text-foreground">
                          Delete original images after generating
                        </span>
                        <span className="text-xs leading-relaxed text-muted-foreground">
                          Files are removed only after every image is reviewed
                          and the summary is saved. The card stays.
                        </span>
                      </span>
                    </label>
                    {deleteAfter && (
                      <p className="border border-destructive/40 bg-destructive/10 px-3 py-2 text-xs leading-relaxed text-destructive">
                        This cannot be undone. {shotCount}{" "}
                        {pluralize(shotCount, "image")} will be permanently
                        deleted after the summary is ready.
                      </p>
                    )}
                  </>
                )}
                <Button
                  type="button"
                  size="sm"
                  className="self-start"
                  onClick={() => handleGenerateClick(level)}
                >
                  Generate {level} summary
                </Button>
              </div>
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

      <Dialog open={deleteOpen} onOpenChange={handleDeleteOpenChange}>
        <DialogContent className="sm:max-w-md">
          <DialogHeader>
            <DialogTitle>Delete &ldquo;{topic.topic}&rdquo;?</DialogTitle>
            <DialogDescription>
              This removes the card, its notes, and its summaries from your
              library.
            </DialogDescription>
          </DialogHeader>
          <div className="flex flex-col gap-3">
            {canDeleteImages && (
              <label className="flex cursor-pointer items-start gap-3 border border-border bg-muted/30 p-3">
                <input
                  type="checkbox"
                  checked={deleteImages}
                  onChange={(event) => setDeleteImages(event.target.checked)}
                  disabled={deleting}
                  className="mt-0.5 size-4 accent-destructive"
                />
                <span className="flex flex-col gap-1">
                  <span className="text-sm font-medium text-foreground">
                    Also delete the screenshot files
                  </span>
                  <span className="text-xs leading-relaxed text-muted-foreground">
                    {deleteImages
                      ? "The original image files will be permanently removed from disk."
                      : "If unchecked, the image files stay on disk and future scans will ignore them."}
                  </span>
                </span>
              </label>
            )}
            {deleteImages && canDeleteImages && (
              <p className="border border-destructive/40 bg-destructive/10 px-3 py-2 text-xs leading-relaxed text-destructive">
                This cannot be undone. {shotCount}{" "}
                {pluralize(shotCount, "image")} will be permanently deleted.
              </p>
            )}
            {deleteError && (
              <p className="text-sm leading-relaxed text-destructive">
                {deleteError}
              </p>
            )}
          </div>
          <DialogFooter>
            <Button
              type="button"
              variant="outline"
              onClick={() => handleDeleteOpenChange(false)}
              disabled={deleting}
            >
              Cancel
            </Button>
            <Button
              type="button"
              variant="destructive"
              onClick={() => void confirmDelete()}
              disabled={deleting}
            >
              {deleting ? (
                <Spinner data-icon="inline-start" />
              ) : (
                <RiDeleteBinLine data-icon="inline-start" />
              )}
              {deleting
                ? "Deleting"
                : deleteImages && canDeleteImages
                  ? "Delete card and images"
                  : "Delete card"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <Dialog
        open={confirmLevel !== null}
        onOpenChange={(nextOpen) => {
          if (!nextOpen) {
            setConfirmLevel(null)
          }
        }}
      >
        <DialogContent className="sm:max-w-md">
          <DialogHeader>
            <DialogTitle>
              Delete images after the {confirmLevel ?? "summary"} summary?
            </DialogTitle>
            <DialogDescription>
              Snapdex will review all {shotCount}{" "}
              {pluralize(shotCount, "screenshot")} first and save the summary.
              Only then will the original image files be permanently deleted.
              The card and its notes stay in your library.
            </DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <Button
              type="button"
              variant="outline"
              onClick={() => setConfirmLevel(null)}
            >
              Cancel
            </Button>
            <Button
              type="button"
              variant="destructive"
              onClick={() => {
                const target = confirmLevel
                setConfirmLevel(null)
                if (target) {
                  void requestSummary(target, true)
                }
              }}
            >
              <RiDeleteBinLine data-icon="inline-start" />
              Generate and delete images
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </Card>
  )
}
