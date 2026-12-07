<template>
  <div class="w-[19rem] rounded-xl border border-slate-200 bg-white shadow-xl" role="dialog" aria-label="Emoji picker">
    <!-- Category tabs -->
    <div class="flex items-center gap-0.5 border-b border-slate-100 px-2 pt-2">
      <button
        v-for="cat in visibleCategories"
        :key="cat.id"
        type="button"
        class="flex-1 rounded-t-md pb-1.5 pt-1 text-lg leading-none transition-colors"
        :class="activeCategory === cat.id ? 'bg-slate-100' : 'opacity-60 hover:opacity-100'"
        :title="cat.label"
        :aria-label="cat.label"
        @click="activeCategory = cat.id"
      >
        {{ cat.icon }}
      </button>
    </div>
    <p class="px-3 pt-2 text-[11px] font-medium text-slate-500">{{ currentCategory.label }}</p>
    <div class="grid max-h-56 grid-cols-8 gap-0.5 overflow-y-auto overscroll-contain p-2">
      <button
        v-for="emoji in currentCategory.emojis"
        :key="emoji"
        type="button"
        class="flex size-8 items-center justify-center rounded-md text-xl hover:bg-slate-100"
        @click="pick(emoji)"
      >
        {{ emoji }}
      </button>
      <p v-if="!currentCategory.emojis.length" class="col-span-8 py-6 text-center text-xs text-slate-400">
        Emojis you use will show up here.
      </p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'

const emit = defineEmits<{ select: [emoji: string] }>()

const RECENT_KEY = 'ss.recentEmojis'
const MAX_RECENT = 24

function loadRecent(): string[] {
  try {
    const raw = JSON.parse(localStorage.getItem(RECENT_KEY) || '[]')
    return Array.isArray(raw) ? raw.filter((e) => typeof e === 'string').slice(0, MAX_RECENT) : []
  } catch {
    return []
  }
}

const recent = ref<string[]>(loadRecent())

const CATEGORIES = [
  {
    id: 'smileys',
    label: 'Smileys',
    icon: '😀',
    emojis: '😀 😃 😄 😁 😆 😅 😂 🤣 😊 😇 🙂 🙃 😉 😌 😍 🥰 😘 😗 😋 😛 😜 🤪 😝 🤗 🤭 🤫 🤔 🤐 🤨 😐 😑 😶 😏 😒 🙄 😬 😮‍💨 🤥 😴 😪 😷 🤒 🤕 🥵 🥶 😵 🤯 🤠 🥳 😎 🤓 🧐 😕 😟 🙁 😮 😯 😲 😳 🥺 😦 😧 😨 😰 😥 😢 😭 😱 😖 😣 😞 😓 😩 😫 🥱 😤 😡 😠 🤬'.split(' '),
  },
  {
    id: 'gestures',
    label: 'People & gestures',
    icon: '👍',
    emojis: '👍 👎 👌 🤌 ✌️ 🤞 🤟 🤘 🤙 👈 👉 👆 👇 ☝️ ✋ 🤚 🖐️ 🖖 👋 🙏 🤝 👏 🙌 👐 🤲 💪 🫡 🫶 ✍️ 👀 🧠 🙋 🙆 🙅 🤷 🤦 💁 🧑‍🔧 👷 🧑‍🏭 🧑‍💼 🧑‍🔬 🧑‍🎨 🧑‍🌾 🧑‍🍳 🧑‍🏫'.split(' '),
  },
  {
    id: 'hearts',
    label: 'Hearts & symbols',
    icon: '❤️',
    emojis: '❤️ 🧡 💛 💚 💙 💜 🖤 🤍 🤎 💔 ❣️ 💕 💞 💓 💗 💖 💘 💝 ✅ ☑️ ✔️ ❌ ❗ ❓ ‼️ ⚠️ 🔥 ⭐ 🌟 ✨ 💯 💥 💬 💭 🕐 ⏰ ⏳ 📌 📍 🔔 ➕ ➖ ✖️ 💲'.split(' '),
  },
  {
    id: 'work',
    label: 'Work & tools',
    icon: '🛠️',
    emojis: '🛠️ 🔧 🔨 🪛 🪚 ⚒️ 🧰 🧱 🪜 🔩 ⚙️ 🧲 🪓 🔌 💡 🔦 🚿 🛁 🚽 🪠 🧹 🧽 🪣 🧯 🏠 🏡 🏢 🏗️ 🚗 🚚 🚐 🛻 📦 📋 📝 📄 📑 📅 📆 🗓️ 💼 💳 💵 💰 🧾 📷 📞 📱 💻 🖨️'.split(' '),
  },
  {
    id: 'nature',
    label: 'Nature & food',
    icon: '🌿',
    emojis: '☀️ 🌤️ ⛅ 🌧️ ⛈️ ❄️ 🌈 🌊 🌱 🌿 🍀 🌳 🌻 🌸 🌼 🍎 🍊 🍋 🍌 🍉 🍇 🍓 🥑 🥕 🌽 🍕 🍔 🌮 🍜 🍰 🎂 ☕ 🍵 🧃 🍺 🥂 🎉 🎊 🎁 🏆 ⚽ 🏀'.split(' '),
  },
]

const allCategories = computed(() => [
  { id: 'recent', label: 'Recently used', icon: '🕘', emojis: recent.value },
  ...CATEGORIES,
])
const visibleCategories = computed(() => allCategories.value)
const activeCategory = ref(recent.value.length ? 'recent' : 'smileys')
const currentCategory = computed(
  () => allCategories.value.find((c) => c.id === activeCategory.value) ?? allCategories.value[1],
)

function pick(emoji: string) {
  recent.value = [emoji, ...recent.value.filter((e) => e !== emoji)].slice(0, MAX_RECENT)
  try {
    localStorage.setItem(RECENT_KEY, JSON.stringify(recent.value))
  } catch {
    /* storage full / disabled — recents just won't persist */
  }
  emit('select', emoji)
}
</script>
