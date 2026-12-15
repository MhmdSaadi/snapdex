"use server"

import { revalidatePath } from "next/cache"

import { BackendError, backendRequest } from "@/services/backend"
import type {
  ActionState,
  AISettingsInput,
  SummaryActionResult,
  SummaryLevel,
} from "@/features/library/types"

export async function scanNowAction(): Promise<ActionState> {
  try {
    const result = await backendRequest<{ scanning: boolean }>("/api/scan", {
      method: "POST",
    })
    revalidatePath("/")
    return { ok: true, scanning: result.scanning }
  } catch {
    return {
      ok: false,
      message: "Couldn't start the scan. Check that the service is running.",
    }
  }
}

export async function deleteTopicAction(
  topicId: number,
  deleteImages: boolean
): Promise<ActionState> {
  if (!Number.isInteger(topicId) || topicId < 1) {
    return { ok: false, message: "Invalid topic." }
  }

  try {
    const result = await backendRequest<{
      deleted: boolean
      deleted_images: number
      ignored_images: number
    }>(`/api/topics/${topicId}`, {
      method: "DELETE",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ delete_images: deleteImages }),
    })
    revalidatePath("/")
    const detail =
      result.deleted_images > 0
        ? `Deleted the card and ${result.deleted_images} image${result.deleted_images === 1 ? "" : "s"}.`
        : result.ignored_images > 0
          ? `Deleted the card. ${result.ignored_images} image${result.ignored_images === 1 ? "" : "s"} kept on disk and ignored by future scans.`
          : "Deleted the card."
    return { ok: true, message: detail }
  } catch (error) {
    if (error instanceof BackendError && error.status === 409) {
      return {
        ok: false,
        message: "A scan is running. Try again after the scan finishes.",
      }
    }
    return {
      ok: false,
      message: "Couldn't delete this topic. Please try again.",
    }
  }
}

export async function generateSummaryAction(
  topicId: number,
  level: Exclude<SummaryLevel, "short">,
  deleteImages = false
): Promise<SummaryActionResult> {
  if (
    !Number.isInteger(topicId) ||
    topicId < 1 ||
    (level !== "medium" && level !== "normal")
  ) {
    return { ok: false, message: "Invalid summary request." }
  }

  try {
    const result = await backendRequest<{
      level: string
      summary: string
      cached: boolean
      deleted_images: number
      images_deleted: boolean
    }>(
      `/api/topics/${topicId}/summary`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ level, delete_images: deleteImages }),
      },
      { timeoutMs: 300000 }
    )
    return {
      ok: true,
      summary: result.summary,
      cached: result.cached,
      deletedImages: result.deleted_images,
      imagesDeleted: result.images_deleted,
    }
  } catch (error) {
    let message = "Couldn't prepare the summary. Please try again."
    if (error instanceof BackendError && error.status === 409) {
      message =
        "This topic is being updated. Try again after the scan finishes."
    } else if (error instanceof BackendError && error.status === 400) {
      message =
        "A screenshot path is outside the screenshot root. Nothing was deleted."
    }
    return { ok: false, message }
  }
}

export async function saveAISettingsAction(
  input: AISettingsInput
): Promise<ActionState> {
  if (input.provider !== "ollama" && input.provider !== "deepseek") {
    return { ok: false, message: "Choose a valid AI provider." }
  }
  if (
    !input.ollamaBaseUrl.trim() ||
    !input.ollamaModel.trim() ||
    !input.deepseekBaseUrl.trim() ||
    !input.deepseekModel.trim()
  ) {
    return { ok: false, message: "Fill in all provider URLs and model names." }
  }

  try {
    await backendRequest<AISettingsInput>("/api/settings/ai", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(input),
    })
    revalidatePath("/")
    return { ok: true, message: "AI settings saved." }
  } catch (error) {
    const message =
      error instanceof BackendError && error.status === 400
        ? error.message
        : "Couldn't save AI settings. Please try again."
    return { ok: false, message }
  }
}

export async function saveScheduleAction(hours: number): Promise<ActionState> {
  if (!Number.isFinite(hours) || hours < 1 || hours > 168) {
    return {
      ok: false,
      message: "Enter a scan interval between 1 and 168 hours.",
    }
  }

  try {
    await backendRequest<{ hours: number }>("/api/settings", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ hours }),
    })
    revalidatePath("/")
    return { ok: true, message: "Scan schedule updated." }
  } catch {
    return {
      ok: false,
      message: "Couldn't save the schedule. Please try again.",
    }
  }
}
