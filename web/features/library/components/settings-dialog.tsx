"use client"

import { useId, useState, useTransition } from "react"
import { useRouter } from "next/navigation"
import { RiSettings3Line } from "@remixicon/react"

import {
  saveAISettingsAction,
  saveScheduleAction,
} from "@/features/library/actions"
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
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group"
import { formatHours } from "@/lib/format"
import type { AIProvider, AISettings } from "@/features/library/types"

const schedulePresets = [
  { value: "6", label: "6h" },
  { value: "12", label: "12h" },
  { value: "24", label: "24h" },
  { value: "48", label: "48h" },
  { value: "168", label: "1 week" },
]

type SettingsTab = "schedule" | "ai"

export function SettingsDialog({
  hours,
  aiSettings,
}: {
  hours: number
  aiSettings: AISettings
}) {
  const [open, setOpen] = useState(false)
  const [tab, setTab] = useState<SettingsTab>("schedule")
  const [value, setValue] = useState(formatHours(hours))
  const [error, setError] = useState<string | null>(null)
  const [pending, startTransition] = useTransition()
  const errorId = useId()

  const [provider, setProvider] = useState<AIProvider>(aiSettings.provider)
  const [ollamaBaseUrl, setOllamaBaseUrl] = useState(aiSettings.ollamaBaseUrl)
  const [ollamaModel, setOllamaModel] = useState(aiSettings.ollamaModel)
  const [deepseekBaseUrl, setDeepseekBaseUrl] = useState(
    aiSettings.deepseekBaseUrl
  )
  const [deepseekModel, setDeepseekModel] = useState(aiSettings.deepseekModel)
  const [deepseekApiKey, setDeepseekApiKey] = useState("")
  const [clearDeepseekApiKey, setClearDeepseekApiKey] = useState(false)
  const [aiError, setAiError] = useState<string | null>(null)
  const [aiPending, startAiTransition] = useTransition()
  const aiErrorId = useId()
  const router = useRouter()

  const numericValue = Number(value)
  const selectedPresets = schedulePresets.some(
    (preset) => Number(preset.value) === numericValue
  )
    ? [String(numericValue)]
    : []
  const busy = pending || aiPending

  function resetAiFields() {
    setProvider(aiSettings.provider)
    setOllamaBaseUrl(aiSettings.ollamaBaseUrl)
    setOllamaModel(aiSettings.ollamaModel)
    setDeepseekBaseUrl(aiSettings.deepseekBaseUrl)
    setDeepseekModel(aiSettings.deepseekModel)
    setDeepseekApiKey("")
    setClearDeepseekApiKey(false)
    setAiError(null)
  }

  function handleOpenChange(nextOpen: boolean) {
    setOpen(nextOpen)
    if (nextOpen) {
      setTab("schedule")
      setValue(formatHours(hours))
      setError(null)
      resetAiFields()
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

  function handleAiSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (
      !ollamaBaseUrl.trim() ||
      !ollamaModel.trim() ||
      !deepseekBaseUrl.trim() ||
      !deepseekModel.trim()
    ) {
      setAiError("Fill in all provider URLs and model names.")
      return
    }
    if (
      provider === "deepseek" &&
      !deepseekApiKey.trim() &&
      !clearDeepseekApiKey &&
      !aiSettings.hasDeepseekApiKey
    ) {
      setAiError("Enter a DeepSeek API key.")
      return
    }

    setAiError(null)
    startAiTransition(async () => {
      const result = await saveAISettingsAction({
        provider,
        ollamaBaseUrl: ollamaBaseUrl.trim(),
        ollamaModel: ollamaModel.trim(),
        deepseekBaseUrl: deepseekBaseUrl.trim(),
        deepseekModel: deepseekModel.trim(),
        deepseekApiKey: deepseekApiKey.trim() || undefined,
        clearDeepseekApiKey,
      })
      if (!result.ok) {
        setAiError(result.message ?? "Couldn't save AI settings.")
        return
      }
      setOpen(false)
      setDeepseekApiKey("")
      setClearDeepseekApiKey(false)
      toast.success(result.message ?? "AI settings saved.")
      router.refresh()
    })
  }

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogTrigger render={<Button type="button" variant="outline" />}>
        <RiSettings3Line data-icon="inline-start" />
        Settings
      </DialogTrigger>
      <DialogContent className="max-h-[90vh] overflow-y-auto sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Settings</DialogTitle>
          <DialogDescription>
            Control scan timing and choose which AI provider Snapdex uses.
          </DialogDescription>
        </DialogHeader>

        <ToggleGroup
          aria-label="Settings section"
          variant="outline"
          size="sm"
          spacing={1}
          deselectable={false}
          value={[tab]}
          onValueChange={(next) => {
            const nextTab = next[0]
            if (nextTab === "schedule" || nextTab === "ai") {
              setTab(nextTab)
              setError(null)
              setAiError(null)
            }
          }}
          className="self-start"
        >
          <ToggleGroupItem value="schedule">Schedule</ToggleGroupItem>
          <ToggleGroupItem value="ai">AI provider</ToggleGroupItem>
        </ToggleGroup>

        <form
          onSubmit={tab === "schedule" ? handleSubmit : handleAiSubmit}
          noValidate
          className="flex flex-col gap-6"
        >
          {tab === "schedule" ? (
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
          ) : (
            <FieldGroup className="gap-5">
              <Field>
                <FieldTitle id="ai-provider-label">Provider</FieldTitle>
                <ToggleGroup
                  aria-labelledby="ai-provider-label"
                  variant="outline"
                  size="sm"
                  spacing={2}
                  deselectable={false}
                  value={[provider]}
                  onValueChange={(next) => {
                    const nextProvider = next[0]
                    if (
                      nextProvider === "ollama" ||
                      nextProvider === "deepseek"
                    ) {
                      setProvider(nextProvider)
                      setAiError(null)
                    }
                  }}
                >
                  <ToggleGroupItem value="ollama">Ollama</ToggleGroupItem>
                  <ToggleGroupItem value="deepseek">DeepSeek</ToggleGroupItem>
                </ToggleGroup>
                <FieldDescription>
                  Saved settings override environment defaults for future AI
                  calls.
                </FieldDescription>
              </Field>

              {provider === "ollama" ? (
                <>
                  <Field>
                    <FieldLabel htmlFor="ollama-base-url">
                      Ollama base URL
                    </FieldLabel>
                    <Input
                      id="ollama-base-url"
                      value={ollamaBaseUrl}
                      onChange={(event) => {
                        setOllamaBaseUrl(event.target.value)
                        setAiError(null)
                      }}
                      placeholder="http://host.docker.internal:11434/v1"
                      autoComplete="off"
                    />
                  </Field>
                  <Field>
                    <FieldLabel htmlFor="ollama-model">Ollama model</FieldLabel>
                    <Input
                      id="ollama-model"
                      value={ollamaModel}
                      onChange={(event) => {
                        setOllamaModel(event.target.value)
                        setAiError(null)
                      }}
                      placeholder="qwen3-vl:8b"
                      autoComplete="off"
                    />
                  </Field>
                </>
              ) : (
                <>
                  <Field>
                    <FieldLabel htmlFor="deepseek-api-key">
                      DeepSeek API key
                    </FieldLabel>
                    <Input
                      id="deepseek-api-key"
                      type="password"
                      value={deepseekApiKey}
                      onChange={(event) => {
                        setDeepseekApiKey(event.target.value)
                        setAiError(null)
                      }}
                      disabled={clearDeepseekApiKey}
                      placeholder={
                        aiSettings.hasDeepseekApiKey
                          ? "Saved key — leave blank to keep it"
                          : "Enter DeepSeek API key"
                      }
                      autoComplete="new-password"
                    />
                    {aiSettings.hasDeepseekApiKey ? (
                      <label className="flex cursor-pointer items-center gap-2 text-xs text-muted-foreground">
                        <input
                          type="checkbox"
                          checked={clearDeepseekApiKey}
                          onChange={(event) => {
                            setClearDeepseekApiKey(event.target.checked)
                            if (event.target.checked) {
                              setDeepseekApiKey("")
                            }
                            setAiError(null)
                          }}
                          className="size-3.5 accent-destructive"
                        />
                        Remove saved API key
                      </label>
                    ) : (
                      <FieldDescription>
                        The key is stored on the server and never shown again
                        after saving.
                      </FieldDescription>
                    )}
                  </Field>
                  <Field>
                    <FieldLabel htmlFor="deepseek-base-url">
                      DeepSeek base URL
                    </FieldLabel>
                    <Input
                      id="deepseek-base-url"
                      value={deepseekBaseUrl}
                      onChange={(event) => {
                        setDeepseekBaseUrl(event.target.value)
                        setAiError(null)
                      }}
                      placeholder="https://api.deepseek.com"
                      autoComplete="off"
                    />
                  </Field>
                  <Field>
                    <FieldLabel htmlFor="deepseek-model">
                      DeepSeek model
                    </FieldLabel>
                    <Input
                      id="deepseek-model"
                      value={deepseekModel}
                      onChange={(event) => {
                        setDeepseekModel(event.target.value)
                        setAiError(null)
                      }}
                      placeholder="deepseek-flash"
                      autoComplete="off"
                    />
                  </Field>
                </>
              )}

              {aiError && (
                <Field data-invalid>
                  <FieldError id={aiErrorId}>{aiError}</FieldError>
                </Field>
              )}
            </FieldGroup>
          )}
          <DialogFooter>
            <Button
              type="button"
              variant="outline"
              onClick={() => setOpen(false)}
              disabled={busy}
            >
              Cancel
            </Button>
            <Button type="submit" disabled={busy}>
              {busy ? (
                <Spinner data-icon="inline-start" />
              ) : (
                <RiSettings3Line data-icon="inline-start" />
              )}
              {busy
                ? "Saving"
                : tab === "schedule"
                  ? "Save schedule"
                  : "Save AI settings"}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  )
}
