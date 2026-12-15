"use client"

import { useId, useState, useTransition } from "react"
import { RiSettings3Line } from "@remixicon/react"

import { saveScheduleAction } from "@/features/library/actions"
import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog"
import {
  Field,
  FieldDescription,
  FieldError,
  FieldGroup,
  FieldLabel,
  FieldTitle,
} from "@/components/ui/field"
import { Input } from "@/components/ui/input"
import { Spinner } from "@/components/ui/spinner"
import { toast } from "@/components/ui/toast"
import {
  ToggleGroup,
  ToggleGroupItem,
} from "@/components/ui/toggle-group"
import { formatHours } from "@/lib/format"

const schedulePresets = [
  { value: "6", label: "6h" },
  { value: "12", label: "12h" },
  { value: "24", label: "24h" },
  { value: "48", label: "48h" },
  { value: "168", label: "1 week" },
]

export function SettingsDialog({ hours }: { hours: number }) {
  const [open, setOpen] = useState(false)
  const [value, setValue] = useState(formatHours(hours))
  const [error, setError] = useState<string | null>(null)
  const [pending, startTransition] = useTransition()
  const errorId = useId()

  const numericValue = Number(value)
  const selectedPresets = schedulePresets.some(
    (preset) => Number(preset.value) === numericValue
  )
    ? [String(numericValue)]
    : []

  function handleOpenChange(nextOpen: boolean) {
    setOpen(nextOpen)
    if (nextOpen) {
      setValue(formatHours(hours))
      setError(null)
    }
  }

  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const nextHours = Number(value)
    if (!value.trim() || !Number.isFinite(nextHours)) {
      setError("Enter a number of hours between 1 and 168.")
      return
    }
    if (nextHours < 1 || nextHours > 168) {
      setError("Choose an interval between 1 and 168 hours.")
      return
    }

    setError(null)
    startTransition(async () => {
      const result = await saveScheduleAction(nextHours)
      if (!result.ok) {
        setError(result.message ?? "Couldn't save the schedule.")
        return
      }
      setOpen(false)
      toast.success(result.message ?? "Scan schedule updated.")
    })
  }

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogTrigger render={<Button type="button" variant="outline" />}>
        <RiSettings3Line data-icon="inline-start" />
        Schedule
      </DialogTrigger>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Scan schedule</DialogTitle>
          <DialogDescription>
            Choose how often Shot Agent checks your screenshot folder for new
            images.
          </DialogDescription>
        </DialogHeader>
        <form onSubmit={handleSubmit} noValidate className="flex flex-col gap-6">
          <FieldGroup className="gap-6">
            <Field data-invalid={Boolean(error)}>
              <FieldLabel htmlFor="scan-hours">Scan every</FieldLabel>
              <div className="flex items-center gap-3">
                <Input
                  id="scan-hours"
                  name="hours"
                  type="number"
                  inputMode="decimal"
                  min={1}
                  max={168}
                  step="any"
                  value={value}
                  onChange={(event) => {
                    setValue(event.target.value)
                    if (error) {
                      setError(null)
                    }
                  }}
                  aria-invalid={Boolean(error)}
                  aria-describedby={error ? errorId : undefined}
                  className="max-w-28 text-base font-medium tabular-nums"
                />
                <span className="text-sm text-muted-foreground">hours</span>
              </div>
              {error ? (
                <FieldError id={errorId}>{error}</FieldError>
              ) : (
                <FieldDescription>
                  Any value from 1 to 168 hours. The scheduler checks once a
                  minute.
                </FieldDescription>
              )}
            </Field>
            <Field>
              <FieldTitle id="quick-schedule-label">Quick picks</FieldTitle>
              <ToggleGroup
                aria-labelledby="quick-schedule-label"
                variant="outline"
                size="sm"
                spacing={2}
                deselectable={false}
                value={selectedPresets}
                onValueChange={(next) => {
                  if (next[0]) {
                    setValue(next[0])
                    setError(null)
                  }
                }}
                className="flex-wrap"
              >
                {schedulePresets.map((preset) => (
                  <ToggleGroupItem key={preset.value} value={preset.value}>
                    {preset.label}
                  </ToggleGroupItem>
                ))}
              </ToggleGroup>
            </Field>
          </FieldGroup>
          <DialogFooter>
            <Button
              type="button"
              variant="outline"
              onClick={() => setOpen(false)}
              disabled={pending}
            >
              Cancel
            </Button>
            <Button type="submit" disabled={pending}>
              {pending ? (
                <Spinner data-icon="inline-start" />
              ) : (
                <RiSettings3Line data-icon="inline-start" />
              )}
              {pending ? "Saving" : "Save schedule"}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  )
}
