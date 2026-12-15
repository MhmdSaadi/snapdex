import { RiLayoutGridLine } from "@remixicon/react"
import { cn } from "cn"

import { Separator } from "@/components/ui/separator"
import type { Category } from "@/features/library/types"

export function CategoryNav({
  categories,
  activeCategory,
  totalTopics,
  onSelect,
}: {
  categories: Category[]
  activeCategory: string
  totalTopics: number
  onSelect: (category: string) => void
}) {
  return (
    <nav aria-label="Categories" className="flex flex-col gap-1">
      <p className="px-3 pb-2 text-[10px] font-semibold tracking-[0.22em] text-muted-foreground uppercase">
        Browse
      </p>
      <button
        type="button"
        onClick={() => onSelect("")}
        aria-pressed={!activeCategory}
        className={cn(
          "flex w-full items-center gap-2.5 border-l-2 px-3 py-2.5 text-left text-sm outline-none transition-colors focus-visible:ring-2 focus-visible:ring-ring/40",
          !activeCategory
            ? "border-primary bg-muted font-medium text-foreground"
            : "border-transparent text-muted-foreground hover:bg-muted/60 hover:text-foreground"
        )}
      >
        <RiLayoutGridLine className="size-3.5 shrink-0" aria-hidden="true" />
        <span className="min-w-0 flex-1 truncate">All screenshots</span>
        <span className="text-[11px] tabular-nums">{totalTopics}</span>
      </button>

      {categories.length > 0 && <Separator className="my-2" />}

      {categories.map((category) => {
        const isActive = activeCategory === category.name
        return (
          <button
            key={category.name}
            type="button"
            onClick={() => onSelect(category.name)}
            aria-pressed={isActive}
            className={cn(
              "flex w-full items-center gap-2.5 border-l-2 px-3 py-2.5 text-left text-sm outline-none transition-colors focus-visible:ring-2 focus-visible:ring-ring/40",
              isActive
                ? "border-primary bg-muted font-medium text-foreground"
                : "border-transparent text-muted-foreground hover:bg-muted/60 hover:text-foreground"
            )}
          >
            <span className="min-w-0 flex-1 truncate">{category.name}</span>
            <span className="text-[11px] tabular-nums">{category.count}</span>
          </button>
        )
      })}
    </nav>
  )
}
