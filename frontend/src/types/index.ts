export interface ClipItem {
  id: number
  content_type: "text" | "image"
  content_text: string | null
  image_path: string | null
  image_url?: string
  thumbnail_url?: string
  is_pinned: number
  created_at: string
  updated_at: string
}

export interface Settings {
  retention_days: number
  auto_start: boolean
}
