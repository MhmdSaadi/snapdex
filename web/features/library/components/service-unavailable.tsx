"use client"

import { useTransition } from "react"
import { useRouter } from "next/navigation"
import { RiErrorWarningLine, RiRefreshLine } from "@remixicon/react"

import { Brand } from "@/features/library/components/brand"
import { Button } from "@/components/ui/button"
import {
  Empty,
  EmptyContent,
  EmptyDescription,
  EmptyHeader,
  EmptyMedia,
  EmptyTitle,
} from "@/components/ui/empty"
import { Spinner } from "@/components/ui/spinner"

export function ServiceUnavailable({
  detail,
  onRetry,
}: {
  detail?: string
  onRetry?: () => void
}) {
  const router = useRouter()
  const [pending, startTransition] = useTransition()

  function retry() {
    startTransition(() => {
      if (onRetry) {
        onRetry()
      } else {
        router.refresh()
      }
    })
  }

  return (
    <main
      id="main-content"
      className="flex min-h-svh items-center justify-center px-5 py-16"
    >
      <div className="flex w-full max-w-2xl flex-col gap-8">
        <Brand className="mx-auto sm:mx-0" />
        <Empty className="border border-dashed border-border bg-card/70 px-6 py-16 sm:py-20">
          <EmptyHeader className="max-w-md gap-3">
            <EmptyMedia variant="icon">
              <RiErrorWarningLine aria-hidden="true" />
            </EmptyMedia>
            <EmptyTitle>The library is out of reach</EmptyTitle>
            <EmptyDescription className="text-sm leading-relaxed">
              Shot Agent couldn&apos;t reach its scanning service. It may still
              be starting up — try again in a moment.
            </EmptyDescription>
          </EmptyHeader>
          {detail && (
            <p className="max-w-md border border-border bg-muted/50 px-4 py-2 font-mono text-xs text-muted-foreground">
              {detail}
            </p>
          )}
          <EmptyContent>
            <Button type="button" onClick={retry} disabled={pending}>
              {pending ? (
                <Spinner data-icon="inline-start" />
              ) : (
                <RiRefreshLine data-icon="inline-start" />
              )}
              {pending ? "Checking" : "Try again"}
            </Button>
          </EmptyContent>
        </Empty>
      </div>
    </main>
  )
}
