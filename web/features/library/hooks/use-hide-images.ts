"use client"

import { useSyncExternalStore } from "react"

const hideImagesListeners = new Set<() => void>()

function readHideImages() {
  try {
    return window.localStorage.getItem("shot-agent:hide-images") !== "0"
  } catch {
    return true
  }
}

function subscribeHideImages(callback: () => void) {
  hideImagesListeners.add(callback)
  window.addEventListener("storage", callback)
  return () => {
    hideImagesListeners.delete(callback)
    window.removeEventListener("storage", callback)
  }
}

function setHideImagesStored(next: boolean) {
  try {
    window.localStorage.setItem("shot-agent:hide-images", next ? "1" : "0")
  } catch {
    // ignore storage errors
  }
  hideImagesListeners.forEach((callback) => callback())
}

const serverHideImages = () => true

export function useHideImages() {
  const hideImages = useSyncExternalStore(
    subscribeHideImages,
    readHideImages,
    serverHideImages
  )

  function toggleImages() {
    setHideImagesStored(!hideImages)
  }

  return { hideImages, toggleImages }
}
