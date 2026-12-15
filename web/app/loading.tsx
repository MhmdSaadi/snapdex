import { Skeleton } from "@/components/ui/skeleton"

const navSlots = ["all", "one", "two", "three", "four"]
const statSlots = ["topics", "shots", "categories", "last-scan"]
const cardSlots = ["one", "two", "three", "four", "five", "six"]
const noteSlots = ["one", "two", "three"]

export default function Loading() {
  return (
    <div className="min-h-svh lg:grid lg:grid-cols-[17rem_minmax(0,1fr)]">
      <aside className="sticky top-0 hidden h-svh flex-col gap-8 border-r border-sidebar-border bg-sidebar px-6 py-7 lg:flex">
        <div className="flex items-center gap-3">
          <Skeleton className="size-9" />
          <div className="flex flex-col gap-1.5">
            <Skeleton className="h-3.5 w-24" />
            <Skeleton className="h-2.5 w-20" />
          </div>
        </div>
        <div className="flex flex-col gap-2">
          <Skeleton className="mb-2 h-2.5 w-14" />
          {navSlots.map((slot) => (
            <Skeleton key={slot} className="h-10 w-full" />
          ))}
        </div>
        <div className="mt-auto flex flex-col gap-4">
          <Skeleton className="h-px w-full" />
          <Skeleton className="h-3 w-full" />
          <Skeleton className="h-3 w-4/5" />
        </div>
      </aside>

      <div className="flex min-w-0 flex-col">
        <div className="flex items-center justify-between border-b border-border px-5 py-3 lg:hidden">
          <div className="flex items-center gap-3">
            <Skeleton className="size-9" />
            <Skeleton className="h-3.5 w-24" />
          </div>
          <Skeleton className="size-9" />
        </div>

        <main className="mx-auto flex w-full max-w-[90rem] flex-1 flex-col gap-10 px-5 py-8 sm:px-8 lg:px-12 lg:py-12">
          <div className="flex flex-col gap-8">
            <div className="flex flex-col gap-6 xl:flex-row xl:items-start xl:justify-between">
              <div className="flex max-w-3xl flex-col gap-4">
                <Skeleton className="h-3 w-40" />
                <Skeleton className="h-12 w-full max-w-xl sm:h-14" />
                <Skeleton className="h-4 w-full max-w-lg" />
                <Skeleton className="h-4 w-3/4 max-w-md" />
              </div>
              <div className="flex gap-2">
                <Skeleton className="h-10 w-28" />
                <Skeleton className="h-10 w-28" />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3 sm:gap-4 xl:grid-cols-4">
              {statSlots.map((slot) => (
                <div
                  key={slot}
                  className="flex flex-col gap-4 bg-card p-5 shadow-sm ring-1 ring-foreground/5"
                >
                  <Skeleton className="h-2.5 w-20" />
                  <Skeleton className="h-9 w-16" />
                  <Skeleton className="h-3 w-32 max-w-full" />
                </div>
              ))}
            </div>
          </div>

          <Skeleton className="h-px w-full" />

          <div className="flex flex-col gap-6">
            <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
              <div className="flex flex-col gap-2">
                <Skeleton className="h-2.5 w-20" />
                <Skeleton className="h-4 w-64 max-w-full" />
              </div>
              <Skeleton className="h-10 w-full lg:max-w-sm" />
            </div>

            <div className="grid grid-cols-1 gap-5 md:grid-cols-2 xl:grid-cols-3 xl:gap-6">
              {cardSlots.map((slot) => (
                <div
                  key={slot}
                  className="flex flex-col gap-5 bg-card pb-6 shadow-sm ring-1 ring-foreground/5"
                >
                  <Skeleton className="aspect-[16/10] w-full" />
                  <div className="flex flex-col gap-2.5 px-5">
                    <Skeleton className="h-2.5 w-24" />
                    <Skeleton className="h-5 w-2/3" />
                  </div>
                  <div className="flex flex-col gap-2 px-5">
                    <Skeleton className="h-3.5 w-full" />
                    <Skeleton className="h-3.5 w-11/12" />
                    <Skeleton className="h-3.5 w-3/4" />
                  </div>
                  <div className="flex flex-col gap-2.5 px-5 pt-2">
                    {noteSlots.map((note) => (
                      <Skeleton key={note} className="h-3.5 w-full" />
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}
