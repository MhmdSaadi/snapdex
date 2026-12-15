import { backendUrl } from "@/services/backend"

export const dynamic = "force-dynamic"

export async function GET() {
  try {
    const response = await fetch(`${backendUrl}/api/health`, {
      cache: "no-store",
      signal: AbortSignal.timeout(3000),
    })
    if (!response.ok) {
      return Response.json({ ok: false }, { status: 503 })
    }
    return Response.json({ ok: true })
  } catch {
    return Response.json({ ok: false }, { status: 503 })
  }
}
