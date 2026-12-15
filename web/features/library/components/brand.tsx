import { RiGalleryLine } from "@remixicon/react"
import { cn } from "cn"

export function Brand({
  onClick,
  className,
}: {
  onClick?: () => void
  className?: string
}) {
  const content = (
    <>
      <span className="flex size-9 shrink-0 items-center justify-center bg-primary text-primary-foreground">
        <RiGalleryLine className="size-4" aria-hidden="true" />
      </span>
      <span className="flex min-w-0 flex-col">
        <span className="font-heading text-sm font-semibold tracking-[0.2em] text-foreground uppercase">
          Shot Agent
        </span>
        <span className="text-[10px] font-medium tracking-[0.22em] text-muted-foreground uppercase">
          Visual archive
        </span>
      </span>
    </>
  )

  if (onClick) {
    return (
      <button
        type="button"
        onClick={onClick}
        className={cn(
          "flex items-center gap-3 text-left outline-none focus-visible:ring-2 focus-visible:ring-ring/40",
          className
        )}
      >
        {content}
      </button>
    )
  }

  return <div className={cn("flex items-center gap-3", className)}>{content}</div>
}
