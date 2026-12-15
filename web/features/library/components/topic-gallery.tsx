"use client"

import { useCallback, useEffect, useState } from "react"
import Image from "next/image"
import {
  RiArrowLeftSLine,
  RiArrowRightSLine,
  RiCloseLine,
  RiExpandDiagonalLine,
  RiImageLine,
} from "@remixicon/react"
import { cn } from "cn"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import type { Shot } from "@/features/library/types"

export function TopicGallery({
  topic,
  category,
  shots,
}: {
  topic: string
  category: string
  shots: Shot[]
}) {
  const [open, setOpen] = useState(false)
  const [index, setIndex] = useState(0)

  const count = shots.length
  const safeIndex = count > 0 ? Math.min(index, count - 1) : 0
  const active = shots[safeIndex]

  const step = useCallback(
    (delta: number) => {
      setIndex((current) =>
        count > 0 ? (current + delta + count) % count : 0
      )
    },
    [count]
  )

  useEffect(() => {
    if (!open || count < 2) {
      return
    }
    function onKeyDown(event: KeyboardEvent) {
      if (event.key === "ArrowLeft") {
        event.preventDefault()
        step(-1)
      } else if (event.key === "ArrowRight") {
        event.preventDefault()
        step(1)
      }
    }
    window.addEventListener("keydown", onKeyDown)
    return () => window.removeEventListener("keydown", onKeyDown)
  }, [open, count, step])

  if (count === 0) {
    return (
      <div className="flex aspect-[16/10] items-center justify-center bg-muted text-muted-foreground">
        <RiImageLine className="size-6" aria-hidden="true" />
        <span className="sr-only">No screenshots for this topic</span>
      </div>
    )
  }

  const visibleShots = shots.slice(0, 3)
  const extra = count - visibleShots.length

  return (
    <>
      <div
        className={cn(
          "relative grid aspect-[16/10] gap-px overflow-hidden bg-border",
          count === 1 && "grid-cols-1",
          count === 2 && "grid-cols-2",
          count > 2 && "grid-cols-3 grid-rows-2"
        )}
      >
        {visibleShots.map((shot, shotIndex) => {
          const showExtra = shotIndex === 2 && extra > 0
          return (
            <button
              key={shot.hash}
              type="button"
              onClick={() => {
                setIndex(shotIndex)
                setOpen(true)
              }}
              aria-label={`Open screenshot ${shotIndex + 1} of ${count}: ${shot.title}`}
              className={cn(
                "group/tile relative block size-full overflow-hidden bg-muted text-left outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-inset",
                count > 2 && shotIndex === 0 && "col-span-2 row-span-2"
              )}
            >
              <Image
                src={`/image/${shot.hash}`}
                alt=""
                fill
                sizes="(min-width: 1280px) 340px, (min-width: 768px) 50vw, 100vw"
                className="object-cover object-top transition-transform duration-500 ease-out group-hover/tile:scale-[1.03]"
              />
              {showExtra ? (
                <span className="absolute inset-0 flex items-center justify-center bg-background/70 backdrop-blur-[2px]">
                  <span className="font-heading text-2xl font-semibold tracking-tight text-foreground tabular-nums">
                    +{extra}
                  </span>
                </span>
              ) : (
                <span className="absolute right-2.5 bottom-2.5 flex size-7 items-center justify-center bg-background/90 text-foreground opacity-0 shadow-sm ring-1 ring-foreground/10 backdrop-blur transition-opacity duration-200 group-hover/tile:opacity-100 group-focus-visible/tile:opacity-100">
                  <RiExpandDiagonalLine
                    className="size-3.5"
                    aria-hidden="true"
                  />
                </span>
              )}
            </button>
          )
        })}
      </div>

      <Dialog open={open} onOpenChange={setOpen}>
        {active && (
          <DialogContent
            showCloseButton={false}
            className="w-[min(96vw,76rem)] max-w-[calc(100%-2rem)] gap-0 overflow-hidden p-0 sm:max-w-5xl"
          >
            <DialogHeader className="flex-row items-start justify-between gap-4 border-b border-border px-5 py-4">
              <div className="flex min-w-0 flex-col gap-1.5">
                <div className="flex flex-wrap items-center gap-2.5">
                  <Badge variant="secondary">{category}</Badge>
                  <span className="text-[10px] font-semibold tracking-[0.18em] text-muted-foreground uppercase tabular-nums">
                    Screenshot {safeIndex + 1} of {count}
                  </span>
                </div>
                <DialogTitle className="truncate text-lg leading-tight">
                  {topic}
                </DialogTitle>
                <DialogDescription className="truncate">
                  {active.title}
                </DialogDescription>
                {active.purpose && (
                  <p className="text-xs leading-relaxed text-muted-foreground">
                    <span className="font-semibold tracking-[0.14em] uppercase">
                      Purpose
                    </span>{" "}
                    {active.purpose}
                  </p>
                )}
                {active.benefit && (
                  <p className="text-xs leading-relaxed text-foreground/80">
                    <span className="font-semibold tracking-[0.14em] uppercase">
                      Benefit
                    </span>{" "}
                    {active.benefit}
                  </p>
                )}
              </div>
              <DialogClose
                render={
                  <Button
                    type="button"
                    variant="ghost"
                    size="icon-sm"
                    aria-label="Close screenshot"
                  />
                }
              >
                <RiCloseLine />
              </DialogClose>
            </DialogHeader>

            <div className="relative flex items-center justify-center bg-muted/60">
              <div className="relative h-[min(64vh,44rem)] w-full">
                <Image
                  key={active.hash}
                  src={`/image/${active.hash}`}
                  alt={active.title}
                  fill
                  sizes="(min-width: 1024px) 960px, 96vw"
                  className="object-contain p-3 sm:p-5"
                />
              </div>
              {count > 1 && (
                <>
                  <Button
                    type="button"
                    variant="secondary"
                    size="icon"
                    onClick={() => step(-1)}
                    aria-label="Previous screenshot"
                    className="absolute top-1/2 left-3 -translate-y-1/2 shadow-md sm:left-4"
                  >
                    <RiArrowLeftSLine />
                  </Button>
                  <Button
                    type="button"
                    variant="secondary"
                    size="icon"
                    onClick={() => step(1)}
                    aria-label="Next screenshot"
                    className="absolute top-1/2 right-3 -translate-y-1/2 shadow-md sm:right-4"
                  >
                    <RiArrowRightSLine />
                  </Button>
                </>
              )}
            </div>

            {count > 1 && (
              <div className="flex items-center gap-3 border-t border-border bg-popover px-5 py-3">
                <span className="shrink-0 text-[10px] font-semibold tracking-[0.18em] text-muted-foreground uppercase">
                  All shots
                </span>
                <div className="flex min-w-0 flex-1 gap-2 overflow-x-auto pb-0.5">
                  {shots.map((shot, shotIndex) => (
                    <button
                      key={shot.hash}
                      type="button"
                      onClick={() => setIndex(shotIndex)}
                      aria-label={`View screenshot ${shotIndex + 1}: ${shot.title}`}
                      aria-current={
                        shotIndex === safeIndex ? "true" : undefined
                      }
                      className={cn(
                        "relative h-12 w-16 shrink-0 overflow-hidden bg-muted ring-offset-2 ring-offset-popover outline-none transition focus-visible:ring-2 focus-visible:ring-ring",
                        shotIndex === safeIndex
                          ? "ring-2 ring-primary"
                          : "opacity-65 hover:opacity-100"
                      )}
                    >
                      <Image
                        src={`/image/${shot.hash}`}
                        alt=""
                        fill
                        sizes="64px"
                        className="object-cover object-top"
                      />
                    </button>
                  ))}
                </div>
              </div>
            )}
          </DialogContent>
        )}
      </Dialog>
    </>
  )
}
