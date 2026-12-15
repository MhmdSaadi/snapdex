"use client"

import { useEffect } from "react"

import { ServiceUnavailable } from "@/features/library/components/service-unavailable"

export default function ErrorPage({
  error,
  reset,
}: {
  error: Error & { digest?: string }
  reset: () => void
}) {
  useEffect(() => {
    console.error(error)
  }, [error])

  return (
    <ServiceUnavailable
      detail="Something unexpected happened while rendering the library."
      onRetry={reset}
    />
  )
}
