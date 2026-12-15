import { getOverview } from "@/features/library/api"
import { LibraryShell } from "@/features/library/components/library-shell"
import { ServiceUnavailable } from "@/features/library/components/service-unavailable"
import type { Overview } from "@/features/library/types"

export const dynamic = "force-dynamic"

type LoadResult =
  | { ok: true; data: Overview }
  | { ok: false; error: string }

async function loadOverview(): Promise<LoadResult> {
  try {
    return { ok: true, data: await getOverview() }
  } catch (error) {
    return {
      ok: false,
      error:
        error instanceof Error
          ? error.message
          : "The screenshot service is unreachable.",
    }
  }
}

export default async function HomePage() {
  const result = await loadOverview()

  if (!result.ok) {
    return <ServiceUnavailable detail={result.error} />
  }

  return <LibraryShell data={result.data} />
}
