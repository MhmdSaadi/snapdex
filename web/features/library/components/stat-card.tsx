import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
} from "@/components/ui/card"

export function StatCard({
  label,
  value,
  note,
}: {
  label: string
  value: string | number
  note: string
}) {
  return (
    <Card size="sm" className="min-w-0 gap-2">
      <CardHeader>
        <CardDescription className="text-[10px] font-semibold tracking-[0.2em] uppercase">
          {label}
        </CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-1.5">
        <p className="font-heading text-3xl font-semibold tracking-tight text-foreground tabular-nums sm:text-4xl">
          {value}
        </p>
        <p className="text-xs leading-relaxed text-muted-foreground">{note}</p>
      </CardContent>
    </Card>
  )
}
