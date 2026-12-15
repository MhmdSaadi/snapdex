import type { NextRequest } from "next/server"

import { backendUrl } from "@/services/backend"

export const dynamic = "force-dynamic"

export async function GET(
  _request: NextRequest,
  { params }: { params: Promise<{ key: string }> }
) {
  const { key } = await params
  if (!/^[a-zA-Z0-9_-]{1,64}$/.test(key)) {
    return new Response("Not found", { status: 404 })
  }

  let upstream: Response
  try {
    upstream = await fetch(`${backendUrl}/image/${encodeURIComponent(key)}`, {
      cache: "no-store",
      signal: AbortSignal.timeout(15000),
    })
  } catch {
    return new Response("Image service unavailable", { status: 502 })
  }

  if (!upstream.ok || !upstream.body) {
    return new Response("Not found", {
      status: upstream.status === 404 ? 404 : 502,
    })
  }

  const headers = new Headers({
    "Content-Type":
      upstream.headers.get("content-type") ?? "application/octet-stream",
    "Cache-Control": "public, max-age=31536000, immutable",
    "X-Content-Type-Options": "nosniff",
  })
  const length = upstream.headers.get("content-length")
  if (length) {
    headers.set("Content-Length", length)
  }

  return new Response(upstream.body, { status: 200, headers })
}
