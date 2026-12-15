"use client"

import { useEffect, useTransition } from "react"
import { useRouter } from "next/navigation"
import { RiScanLine } from "@remixicon/react"

import { scanNowAction } from "@/features/library/actions"
import { Button } from "@/components/ui/button"
import { Spinner } from "@/components/ui/spinner"
import { toast } from "@/components/ui/toast"

export function ScanButton({
  scanning,
  className,
}: {
  scanning: boolean
  className?: string
}) {
  const [pending, startTransition] = useTransition()
  const busy = pending || scanning

  function handleScan() {
    startTransition(async () => {
      const result = await scanNowAction()
      if (!result.ok) {
        toast.error(result.message ?? "Couldn't start the scan.")
        return
      }
      if (result.scanning) {
        toast("Scan started", {
          description: "New topics will show up here as they are organized.",
        })
      } else {
        toast.success("Library checked", {
          description: "Everything is already organized.",
        })
      }
    })
  }

  return (
    <Button
      type="button"
      onClick={handleScan}
      disabled={busy}
      aria-busy={busy}
      className={className}
    >
      {busy ? (
        <Spinner data-icon="inline-start" />
      ) : (
        <RiScanLine data-icon="inline-start" />
      )}
      {busy ? "Scanning" : "Scan now"}
    </Button>
  )
}

export function ScanRefresher({ scanning }: { scanning: boolean }) {
  const router = useRouter()

  useEffect(() => {
    if (!scanning) {
      return
    }
    const timer = window.setInterval(() => router.refresh(), 3000)
    return () => window.clearInterval(timer)
  }, [scanning, router])

  return null
}
