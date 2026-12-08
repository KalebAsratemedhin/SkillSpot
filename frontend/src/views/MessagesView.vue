<template>
  <AppLayout>
    <div class="h-full flex overflow-hidden bg-white">
      <!-- Inbox -->
      <aside
        class="w-full md:w-80 lg:w-[22rem] flex-col min-h-0 shrink-0 border-r border-slate-200"
        :class="selectedConversation ? 'hidden md:flex' : 'flex'"
      >
        <div class="shrink-0 px-4 pt-5 pb-3 space-y-3">
          <div class="flex items-center justify-between gap-2">
            <h1 class="text-xl font-bold text-midnight tracking-tight">Messages</h1>
            <div ref="composeMenuRef" class="relative">
              <button
                type="button"
                class="size-9 rounded-lg text-slate-600 hover:bg-slate-100 hover:text-midnight flex items-center justify-center transition-colors"
                aria-label="New conversation"
                title="New conversation"
                @click="composeMenuOpen = !composeMenuOpen"
              >
                <span class="material-symbols-outlined text-[22px]">edit_square</span>
              </button>
              <div
                v-if="composeMenuOpen"
                class="absolute right-0 top-11 z-30 w-44 rounded-lg border border-slate-200 bg-white py-1 shadow-lg"
              >
                <button type="button" :class="menuItemClass" @click="openNewChat">
                  <span class="material-symbols-outlined text-[18px] text-slate-500">chat</span>
                  New chat
                </button>
                <button type="button" :class="menuItemClass" @click="openNewGroup">
                  <span class="material-symbols-outlined text-[18px] text-slate-500">group_add</span>
                  New group
                </button>
              </div>
            </div>
          </div>
          <div class="relative">
            <span class="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 text-[18px]">search</span>
            <input
              v-model="searchQuery"
              class="w-full h-9 rounded-lg bg-slate-100 pl-9 pr-3 text-sm text-midnight placeholder:text-slate-400 outline-none focus:bg-white focus:ring-1 focus:ring-slate-300"
              placeholder="Search"
              type="search"
            />
          </div>
        </div>

        <div class="flex-1 min-h-0 overflow-y-auto px-2 pb-2">
          <SkeletonList
            v-if="messagingStore.loading && validConversations.length === 0"
            :rows="6"
            avatar-class="size-11"
            :divided="false"
            row-class="px-3 py-3"
          />
          <div v-else-if="messagingStore.error" class="text-center py-8 px-4">
            <p class="text-red-500 text-sm">{{ messagingStore.error }}</p>
          </div>
          <div v-else-if="validConversations.length === 0" class="text-center py-12 px-6">
            <span class="material-symbols-outlined text-slate-300 text-4xl">forum</span>
            <p class="mt-2 text-midnight text-sm font-semibold">
              {{ searchQuery.trim() ? 'No matching conversations' : 'No conversations yet' }}
            </p>
            <p v-if="!searchQuery.trim()" class="text-slate-500 text-xs mt-1 leading-relaxed">
              Start a chat here, or message someone from a job.
            </p>
            <button
              v-if="!searchQuery.trim()"
              type="button"
              class="mt-4 text-sm font-semibold text-midnight underline underline-offset-4 hover:text-amber"
              @click="openNewChat"
            >
              Start a chat
            </button>
          </div>
          <button
            v-for="conv in validConversations"
            :key="conv.id"
            type="button"
            class="w-full flex items-center gap-3 rounded-lg px-2.5 py-2.5 text-left transition-colors"
            :class="selectedConversation === conv.id ? 'bg-slate-100' : 'hover:bg-slate-50'"
            @click="selectConversation(conv.id)"
          >
            <div class="relative shrink-0">
              <UserAvatar
                :src="conv.other_participant?.avatar"
                :name="getConversationDisplayName(conv)"
                size-class="size-11"
                text-class="text-sm"
              />
              <span
                v-if="conv.other_participant?.is_online"
                class="absolute bottom-0 right-0 size-3 rounded-full border-2 border-white bg-emerald-500"
                title="Online"
              />
            </div>
            <div class="flex-1 min-w-0">
              <div class="flex items-baseline justify-between gap-2">
                <p class="flex min-w-0 items-center gap-1.5">
                  <span
                    class="text-sm text-midnight truncate"
                    :class="hasUnread(conv) ? 'font-bold' : 'font-semibold'"
                  >{{ getConversationDisplayName(conv) }}</span>
                  <ProviderBadge :badge="conv.other_participant?.badge" compact />
                </p>
                <span
                  class="shrink-0 text-[11px]"
                  :class="hasUnread(conv) ? 'font-semibold text-amber-dark' : 'text-slate-400'"
                >
                  {{ formatListTime(conversationTime(conv)) }}
                </span>
              </div>
              <p v-if="conv.job_title" class="text-[11px] text-slate-500 truncate">{{ conv.job_title }}</p>
              <div class="flex items-center justify-between gap-2 mt-0.5">
                <p
                  class="text-[13px] truncate"
                  :class="hasUnread(conv) ? 'text-midnight font-medium' : 'text-slate-500'"
                >
                  {{ conversationPreview(conv) }}
                </p>
                <span
                  v-if="hasUnread(conv)"
                  class="shrink-0 min-w-5 h-5 px-1.5 rounded-full bg-amber text-midnight text-[10px] font-bold flex items-center justify-center"
                >
                  {{ conv.unread_count > 99 ? '99+' : conv.unread_count }}
                </span>
              </div>
            </div>
          </button>
        </div>
      </aside>

      <!-- Thread -->
      <section
        class="flex-col min-h-0 min-w-0 flex-1 overflow-hidden bg-slate-50"
        :class="selectedConversation ? 'flex' : 'hidden md:flex'"
      >
        <template v-if="selectedConversation && activeConversation">
          <header class="shrink-0 h-16 flex items-center gap-3 px-3 md:px-5 border-b border-slate-200 bg-white">
            <button
              type="button"
              class="md:hidden size-9 -ml-1 rounded-lg text-slate-600 hover:bg-slate-100 flex items-center justify-center"
              aria-label="Back to conversations"
              @click="router.push({ name: 'messages' })"
            >
              <span class="material-symbols-outlined">arrow_back</span>
            </button>
            <component
              :is="peerProfileLink ? RouterLink : 'div'"
              :to="peerProfileLink || undefined"
              class="shrink-0"
              :title="peerProfileLink ? 'View profile' : undefined"
            >
              <UserAvatar
                :src="activeConversation.other_participant?.avatar"
                :name="getConversationDisplayName(activeConversation)"
                size-class="size-10"
                text-class="text-sm"
              />
            </component>
            <div class="min-w-0 flex-1">
              <div class="flex min-w-0 items-center gap-2">
                <router-link
                  v-if="peerProfileLink"
                  :to="peerProfileLink"
                  class="block text-sm font-semibold text-midnight truncate hover:underline underline-offset-2"
                  title="View profile"
                >
                  {{ getConversationDisplayName(activeConversation) }}
                </router-link>
                <p v-else class="text-sm font-semibold text-midnight truncate">
                  {{ getConversationDisplayName(activeConversation) }}
                </p>
                <ProviderBadge v-if="!isGroupChat" :badge="activeConversation.other_participant?.badge" />
              </div>
              <p class="flex items-center gap-1.5 text-xs truncate" :class="peerIsOnline ? 'text-emerald-600' : 'text-slate-500'">
                <template v-if="!isGroupChat">{{ peerPresenceLabel }}</template>
                <template v-if="activeConversation.job_title">
                  <span v-if="!isGroupChat" class="text-slate-300">·</span>
                  <span class="text-slate-500 truncate">{{ activeConversation.job_title }}</span>
                </template>
              </p>
            </div>
            <button
              type="button"
              class="hidden xl:flex size-9 rounded-lg items-center justify-center transition-colors"
              :class="detailsOpen ? 'bg-slate-100 text-midnight' : 'text-slate-500 hover:bg-slate-100 hover:text-midnight'"
              :aria-pressed="detailsOpen"
              aria-label="Conversation details"
              title="Conversation details"
              @click="detailsOpen = !detailsOpen"
            >
              <span class="material-symbols-outlined text-[22px]">info</span>
            </button>
          </header>

          <div ref="messagesScrollRef" class="flex-1 min-h-0 overflow-y-auto px-3 md:px-6 py-4">
            <div class="mx-auto max-w-3xl">
              <p
                v-if="!messagingStore.messages.length"
                class="py-16 text-center text-sm text-slate-500"
              >
                No messages yet. Say hello 👋
              </p>
              <template v-for="item in messageItems" :key="item.key">
                <div v-if="item.kind === 'day'" class="flex items-center gap-3 my-5">
                  <div class="h-px flex-1 bg-slate-200" />
                  <span class="text-[11px] font-medium text-slate-500">{{ item.label }}</span>
                  <div class="h-px flex-1 bg-slate-200" />
                </div>
                <div
                  v-else
                  :id="`msg-${item.message.id}`"
                  class="group flex items-end gap-2"
                  :class="[
                    item.mine ? 'flex-row-reverse' : 'flex-row',
                    item.firstInGroup ? 'mt-3' : 'mt-0.5',
                  ]"
                >
                  <!-- Avatar (shown once, at the bottom of each group) -->
                  <div class="w-7 shrink-0">
                    <UserAvatar
                      v-if="item.lastInGroup"
                      :src="avatarFor(item)"
                      :name="nameFor(item)"
                      size-class="size-7"
                      rounded-class="rounded-full"
                      :fallback-class="item.mine ? 'bg-midnight text-white' : 'bg-slate-200 text-midnight'"
                      text-class="text-[10px] font-bold"
                    />
                  </div>

                  <div class="flex min-w-0 max-w-[80%] sm:max-w-[68%] flex-col" :class="item.mine ? 'items-end' : 'items-start'">
                    <p
                      v-if="isGroupChat && !item.mine && item.firstInGroup && item.message.sender_name"
                      class="mb-1 px-1 text-[11px] font-medium text-slate-500"
                    >
                      {{ item.message.sender_name }}
                    </p>

                    <!-- Replied-to message: caption + faded copy tucked behind the bubble -->
                    <template v-if="item.message.reply_preview">
                      <p
                        class="mb-1 flex items-center gap-1 px-1 text-[11px] text-slate-500"
                        :class="item.firstInGroup ? '' : 'mt-2'"
                      >
                        <span class="material-symbols-outlined text-[14px]">reply</span>
                        {{ replyCaption(item.mine, item.message.reply_preview) }}
                      </p>
                      <button
                        type="button"
                        class="-mb-3 max-w-full rounded-2xl bg-slate-100 px-3.5 pb-5 pt-2 text-left text-xs leading-relaxed text-slate-500 transition-colors hover:bg-slate-200/70"
                        :title="'Jump to message'"
                        @click.stop="scrollToMessage(item.message.reply_preview.id)"
                      >
                        <span class="line-clamp-2 break-words">
                          {{ item.message.reply_preview.content || (item.message.reply_preview.has_attachments ? 'Attachment' : 'Message') }}
                        </span>
                      </button>
                    </template>

                    <div class="relative flex max-w-full items-center gap-1" :class="item.mine ? 'flex-row-reverse' : 'flex-row'">
                      <!-- Bubble -->
                      <div
                        class="min-w-0 rounded-2xl transition-shadow"
                        :class="[
                          isEmojiOnly(item.message)
                            ? 'px-1'
                            : item.mine
                              ? 'bg-midnight text-white px-3.5 py-2'
                              : 'bg-white text-midnight ring-1 ring-slate-200 px-3.5 py-2',
                          item.mine && !item.lastInGroup ? 'rounded-br-md' : '',
                          item.mine && !item.firstInGroup ? 'rounded-tr-md' : '',
                          !item.mine && !item.lastInGroup ? 'rounded-bl-md' : '',
                          !item.mine && !item.firstInGroup ? 'rounded-tl-md' : '',
                          highlightedId === item.message.id ? 'ring-2 ring-amber' : '',
                        ]"
                        @click="toggleActions(item.message.id)"
                      >
                        <p
                          v-if="item.message.is_forwarded"
                          class="mb-1 flex items-center gap-1 text-[11px] italic"
                          :class="item.mine ? 'text-white/60' : 'text-slate-500'"
                        >
                          <span class="material-symbols-outlined text-[14px]">forward</span>Forwarded
                        </p>
                        <p
                          v-if="item.message.content"
                          class="break-words whitespace-pre-wrap"
                          :class="isEmojiOnly(item.message) ? 'text-4xl leading-tight' : 'text-sm leading-relaxed'"
                        >{{ item.message.content }}</p>
                        <div
                          v-if="item.message.attachments?.length"
                          class="space-y-1.5"
                          :class="item.message.content ? 'mt-2' : ''"
                        >
                          <a
                            v-for="att in item.message.attachments"
                            :key="att.id"
                            :href="att.file || undefined"
                            :target="att.file ? '_blank' : undefined"
                            :rel="att.file ? 'noopener noreferrer' : undefined"
                            class="flex items-center gap-2 rounded-lg px-2.5 py-2 text-xs font-medium"
                            :class="[
                              item.mine ? 'bg-white/10' : 'bg-slate-50 ring-1 ring-slate-200',
                              att.file ? 'hover:opacity-90 cursor-pointer' : 'cursor-default',
                            ]"
                            @click.stop
                          >
                            <span class="material-symbols-outlined text-[18px] shrink-0">
                              {{ attachmentIcon(att.file_type || att.file_name) }}
                            </span>
                            <span class="truncate min-w-0">{{ att.file_name || 'Attachment' }}</span>
                            <span v-if="att.file_size" class="shrink-0 opacity-60">{{ formatFileSize(att.file_size) }}</span>
                          </a>
                        </div>
                      </div>

                      <!-- Hover / tap actions -->
                      <div
                        v-if="!String(item.message.id).startsWith('temp-')"
                        class="flex shrink-0 items-center gap-0.5 transition-opacity"
                        :class="activeActionsId === item.message.id ? 'opacity-100' : 'opacity-0 group-hover:opacity-100 focus-within:opacity-100'"
                      >
                        <button type="button" :class="msgActionClass" title="Reply" aria-label="Reply" @click.stop="startReply(item.message)">
                          <span class="material-symbols-outlined text-[18px]">reply</span>
                        </button>
                        <button type="button" :class="msgActionClass" title="Forward" aria-label="Forward" @click.stop="openForward(item.message)">
                          <span class="material-symbols-outlined text-[18px]">forward</span>
                        </button>
                        <button
                          v-if="item.message.content"
                          type="button"
                          :class="msgActionClass"
                          title="Copy text"
                          aria-label="Copy text"
                          @click.stop="copyMessage(item.message)"
                        >
                          <span class="material-symbols-outlined text-[18px]">content_copy</span>
                        </button>
                      </div>
                    </div>

                    <!-- Time + delivery status -->
                    <p
                      v-if="item.lastInGroup"
                      class="mt-1 flex items-center gap-1 px-1 text-[10px] text-slate-400"
                    >
                      {{ formatTime(item.message.created_at) }}
                      <template v-if="item.mine">
                        <span
                          class="material-symbols-outlined text-[15px] leading-none"
                          :class="statusMeta(item.message).cls"
                          :title="statusMeta(item.message).label"
                          :aria-label="statusMeta(item.message).label"
                        >{{ statusMeta(item.message).icon }}</span>
                        <span v-if="isLastMine(item.message) && statusMeta(item.message).state === 'read'" class="text-sky-500">Seen</span>
                      </template>
                    </p>
                  </div>
                </div>
              </template>
            </div>
          </div>

          <!-- Composer -->
          <div class="shrink-0 border-t border-slate-200 bg-white px-3 md:px-6 py-3">
            <div class="mx-auto max-w-3xl">
              <!-- Replying to -->
              <div v-if="replyingTo" class="mb-2 flex items-start gap-2 px-1">
                <div class="min-w-0 flex-1 text-xs">
                  <p class="text-slate-500">
                    Replying to
                    <span class="font-semibold text-midnight">{{ isMine(replyingTo) ? 'yourself' : (replyingTo.sender_name || getConversationDisplayName(activeConversation)) }}</span>
                  </p>
                  <p class="mt-0.5 truncate text-slate-400">
                    {{ replyingTo.content || (replyingTo.attachments?.length ? 'Attachment' : 'Message') }}
                  </p>
                </div>
                <button
                  type="button"
                  class="size-6 shrink-0 rounded-full flex items-center justify-center text-slate-400 hover:bg-slate-100 hover:text-midnight"
                  aria-label="Cancel reply"
                  @click="replyingTo = null"
                >
                  <span class="material-symbols-outlined text-[16px]">close</span>
                </button>
              </div>
              <div v-if="pendingFiles.length" class="flex flex-wrap gap-2 mb-2">
                <div
                  v-for="(file, idx) in pendingFiles"
                  :key="`${file.name}-${idx}`"
                  class="inline-flex items-center gap-1.5 rounded-lg bg-slate-100 pl-2.5 pr-1 py-1 text-xs text-midnight max-w-[220px]"
                >
                  <span class="material-symbols-outlined text-[14px] text-slate-500 shrink-0">attach_file</span>
                  <span class="truncate">{{ file.name }}</span>
                  <button
                    type="button"
                    class="size-6 rounded-md hover:bg-slate-200 flex items-center justify-center text-slate-500"
                    aria-label="Remove file"
                    @click="removePendingFile(idx)"
                  >
                    <span class="material-symbols-outlined text-[14px]">close</span>
                  </button>
                </div>
              </div>
              <form
                class="flex items-end gap-2 rounded-xl border border-slate-200 bg-white p-1.5 focus-within:border-slate-400 transition-colors"
                @submit.prevent="handleSendMessage"
              >
                <input ref="fileInputRef" type="file" class="hidden" multiple @change="onFilesPicked" />
                <button
                  type="button"
                  class="size-9 shrink-0 rounded-lg text-slate-500 hover:text-midnight hover:bg-slate-100 flex items-center justify-center transition-colors"
                  title="Attach files"
                  aria-label="Attach files"
                  @click="fileInputRef?.click()"
                >
                  <span class="material-symbols-outlined text-[20px]">attach_file</span>
                </button>
                <div ref="emojiRef" class="relative shrink-0">
                  <button
                    type="button"
                    class="size-9 rounded-lg flex items-center justify-center transition-colors"
                    :class="showEmoji ? 'bg-slate-100 text-midnight' : 'text-slate-500 hover:text-midnight hover:bg-slate-100'"
                    title="Emoji"
                    aria-label="Emoji"
                    :aria-expanded="showEmoji"
                    @click="showEmoji = !showEmoji"
                  >
                    <span class="material-symbols-outlined text-[20px]">sentiment_satisfied</span>
                  </button>
                  <EmojiPicker v-if="showEmoji" class="absolute bottom-full left-0 mb-2 z-30" @select="insertEmoji" />
                </div>
                <textarea
                  ref="composerRef"
                  v-model="messageForm.content"
                  rows="1"
                  class="flex-1 min-w-0 max-h-40 resize-none bg-transparent py-2 text-sm leading-5 text-midnight placeholder:text-slate-400 outline-none"
                  :placeholder="replyingTo ? 'Write a reply…' : 'Write a message…'"
                  @input="autoGrow"
                  @keydown.enter.exact.prevent="handleSendMessage"
                  @keydown.esc="replyingTo = null; showEmoji = false"
                />
                <button
                  type="submit"
                  class="size-9 shrink-0 rounded-lg flex items-center justify-center transition-colors"
                  :class="canSend ? 'bg-midnight text-white hover:bg-midnight-light' : 'bg-slate-100 text-slate-400'"
                  :disabled="!canSend"
                  aria-label="Send"
                >
                  <span class="material-symbols-outlined text-[20px]">send</span>
                </button>
              </form>
              <p class="hidden md:block mt-1.5 px-1 text-[11px] text-slate-400">
                Enter to send · Shift + Enter for a new line
              </p>
            </div>
          </div>
        </template>

        <div v-else class="flex-1 flex flex-col items-center justify-center px-4 text-center">
          <span class="material-symbols-outlined text-slate-300 text-5xl">chat_bubble</span>
          <p class="mt-3 text-midnight font-semibold">Select a conversation</p>
          <p class="text-slate-500 text-sm mt-1 max-w-xs">Choose a chat from the list, or start a new one.</p>
          <Button variant="outline" class="mt-5 border-slate-200 text-midnight" @click="openNewChat">
            New chat
          </Button>
        </div>
      </section>

      <!-- Details -->
      <aside
        v-if="selectedConversation && activeConversation"
        class="w-80 shrink-0 flex-col min-h-0 border-l border-slate-200 bg-white"
        :class="detailsOpen ? 'hidden xl:flex' : 'hidden'"
      >
        <div class="px-6 pt-8 pb-6 text-center border-b border-slate-100">
          <UserAvatar
            class="mx-auto"
            :src="activeConversation.other_participant?.avatar"
            :name="getConversationDisplayName(activeConversation)"
            size-class="size-20"
            text-class="text-2xl"
          />
          <router-link
            v-if="peerProfileLink"
            :to="peerProfileLink"
            class="mt-3 block text-base font-semibold text-midnight truncate hover:underline underline-offset-2"
          >
            {{ getConversationDisplayName(activeConversation) }}
          </router-link>
          <p v-else class="mt-3 text-base font-semibold text-midnight truncate">
            {{ getConversationDisplayName(activeConversation) }}
          </p>
          <ProviderBadge v-if="!isGroupChat" :badge="activeConversation.other_participant?.badge" class="mt-1.5" />
          <p v-if="activeConversation.other_participant?.email && !isGroupChat" class="mt-0.5 text-xs text-slate-500 truncate">
            {{ activeConversation.other_participant.email }}
          </p>
          <router-link
            v-if="peerProfileLink"
            :to="peerProfileLink"
            class="mt-4 inline-flex h-8 items-center gap-1 rounded-lg border border-slate-200 px-3 text-xs font-semibold text-midnight hover:bg-slate-50"
          >
            View profile
          </router-link>
        </div>

        <div class="flex-1 min-h-0 overflow-y-auto px-5 py-5 space-y-7">
          <!-- 1:1 — contracts with this person -->
          <section v-if="!isGroupChat">
            <div class="flex items-center justify-between mb-2">
              <h2 :class="[asideHeadingClass, 'mb-0']">Contracts</h2>
              <router-link
                v-if="newContractLink"
                :to="newContractLink"
                class="inline-flex items-center gap-0.5 rounded-md px-1.5 py-1 text-xs font-semibold text-slate-600 hover:bg-slate-100 hover:text-midnight"
              >
                <span class="material-symbols-outlined text-[16px]">add</span>
                New
              </router-link>
            </div>
            <SkeletonList v-if="peerContractsLoading" :rows="2" avatar="none" :divided="false" row-class="px-2 py-2" />
            <ul v-else-if="peerContractsPage.length" class="-mx-2">
              <li v-for="c in peerContractsPage" :key="c.id">
                <router-link
                  :to="`/contracts/${c.id}`"
                  class="block rounded-lg px-2 py-2 hover:bg-slate-50 transition-colors"
                >
                  <p class="text-sm font-medium text-midnight truncate">{{ c.title || c.job_title || 'Contract' }}</p>
                  <div class="mt-0.5 flex items-center justify-between gap-2 text-xs">
                    <span class="text-slate-500 capitalize">{{ c.status?.replace(/_/g, ' ').toLowerCase() }}</span>
                    <span class="font-medium text-slate-700">{{ c.payment_schedule === 'HOURLY' && c.hourly_rate != null ? `$${Number(c.hourly_rate).toLocaleString()}/hr` : `$${Number(c.total_amount || 0).toLocaleString()}` }}</span>
                  </div>
                </router-link>
              </li>
            </ul>
            <div v-else class="text-xs text-slate-500">
              <p>No contracts with this person yet.</p>
              <router-link
                v-if="newContractLink"
                :to="newContractLink"
                class="mt-3 inline-flex h-8 items-center gap-1 rounded-lg bg-midnight px-3 text-xs font-semibold text-white hover:bg-midnight-light"
              >
                <span class="material-symbols-outlined text-[16px]">add</span>
                Create contract
              </router-link>
            </div>
            <MiniPager v-model:page="peerContractsPageNum" :total="peerContractsTotalPages" />
          </section>

          <!-- Group — members -->
          <section v-else>
            <h2 :class="asideHeadingClass">Members</h2>
            <ul v-if="groupMembersPage.length" class="space-y-1">
              <li v-for="m in groupMembersPage" :key="m.id" class="flex items-center gap-2.5 py-1">
                <UserAvatar :src="m.avatar" :name="m.name" size-class="size-8" text-class="text-xs" fallback-class="bg-midnight text-white" />
                <p class="text-sm font-medium text-midnight truncate">{{ m.name }}</p>
              </li>
            </ul>
            <p v-else class="text-xs text-slate-500">No members listed yet.</p>
            <MiniPager v-model:page="groupMembersPageNum" :total="groupMembersTotalPages" />
          </section>

          <section>
            <h2 :class="asideHeadingClass">Shared files</h2>
            <ul v-if="filesPage.length" class="-mx-2">
              <li v-for="att in filesPage" :key="att.id">
                <a
                  :href="att.file || undefined"
                  :target="att.file ? '_blank' : undefined"
                  :rel="att.file ? 'noopener noreferrer' : undefined"
                  class="flex items-center gap-2.5 rounded-lg px-2 py-2 text-sm text-midnight hover:bg-slate-50"
                  :class="att.file ? 'cursor-pointer' : 'cursor-default opacity-70'"
                >
                  <span class="size-8 shrink-0 rounded-lg bg-slate-100 flex items-center justify-center">
                    <span class="material-symbols-outlined text-[18px] text-slate-500">{{ attachmentIcon(att.file_type || att.file_name) }}</span>
                  </span>
                  <span class="min-w-0">
                    <span class="block truncate">{{ att.file_name || 'Attachment' }}</span>
                    <span v-if="att.file_size" class="block text-[11px] text-slate-400">{{ formatFileSize(att.file_size) }}</span>
                  </span>
                </a>
              </li>
            </ul>
            <p v-else class="text-xs text-slate-500">Files shared in this chat will show up here.</p>
            <MiniPager v-model:page="filesPageNum" :total="filesTotalPages" />
          </section>
        </div>
      </aside>
    </div>

    <!-- Forward -->
    <Dialog v-model:open="showForward">
      <DialogContent class="sm:max-w-[440px]">
        <DialogHeader>
          <DialogTitle>Forward message</DialogTitle>
          <DialogDescription class="truncate">
            {{ forwardingMessage?.content || (forwardingMessage?.attachments?.length ? '📎 Attachment' : '') }}
          </DialogDescription>
        </DialogHeader>
        <div class="space-y-3 py-1">
          <div class="relative">
            <span class="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 text-[18px]">search</span>
            <input
              v-model="forwardQuery"
              class="w-full h-10 rounded-lg border border-slate-200 bg-white pl-9 pr-3 text-sm text-midnight placeholder:text-slate-400 outline-none focus:border-slate-400"
              placeholder="Search conversations"
              type="search"
            />
          </div>
          <ul class="max-h-72 overflow-y-auto overscroll-contain -mx-1">
            <li v-for="conv in forwardTargets" :key="conv.id">
              <div class="flex items-center gap-3 rounded-lg px-2 py-2 hover:bg-slate-50">
                <UserAvatar
                  :src="conv.other_participant?.avatar"
                  :name="getConversationDisplayName(conv)"
                  size-class="size-9"
                  rounded-class="rounded-full"
                  text-class="text-xs"
                />
                <p class="flex min-w-0 flex-1 items-center gap-1.5">
                  <span class="truncate text-sm font-medium text-midnight">{{ getConversationDisplayName(conv) }}</span>
                  <ProviderBadge :badge="conv.other_participant?.badge" compact />
                </p>
                <span v-if="forwardedTo.has(conv.id)" class="flex items-center gap-1 text-xs font-semibold text-emerald-600">
                  <span class="material-symbols-outlined text-[16px]">check</span>Sent
                </span>
                <Button
                  v-else
                  size="sm"
                  class="h-8 rounded-lg"
                  :disabled="forwardingTo === conv.id"
                  @click="forwardTo(conv)"
                >
                  {{ forwardingTo === conv.id ? 'Sending…' : 'Send' }}
                </Button>
              </div>
            </li>
            <li v-if="!forwardTargets.length" class="py-8 text-center text-sm text-slate-500">No conversations found</li>
          </ul>
        </div>
        <DialogFooter>
          <DialogClose as-child>
            <Button type="button" variant="outline">Done</Button>
          </DialogClose>
        </DialogFooter>
      </DialogContent>
    </Dialog>

    <!-- New chat -->
    <Dialog v-model:open="showNewChat">
      <DialogContent class="sm:max-w-[440px]">
        <DialogHeader>
          <DialogTitle>New chat</DialogTitle>
          <DialogDescription>Search for someone to message.</DialogDescription>
        </DialogHeader>
        <div class="space-y-3 py-1">
          <div class="relative">
            <span
              class="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 text-[18px]"
            >search</span>
            <input
              v-model="peopleQuery"
              class="w-full rounded-xl border border-slate-200 bg-white pl-9 pr-3 py-2.5 text-sm text-midnight placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-amber/25 focus:border-amber/60"
              placeholder="Name or skill…"
              type="search"
              @input="onPeopleSearch"
            />
          </div>
          <div class="max-h-64 overflow-y-auto rounded-xl border border-slate-200 bg-slate-50/50 divide-y divide-slate-200">
            <SkeletonList v-if="peopleLoading" :rows="3" avatar-class="size-9" row-class="bg-white px-3 py-2.5" />
            <p v-else-if="!peopleResults.length" class="py-8 text-center text-sm text-slate-500">
              {{ peopleQuery.trim() ? 'No people found' : 'Type to search providers' }}
            </p>
            <button
              v-for="person in peopleResults"
              :key="person.user_id"
              type="button"
              class="w-full flex items-center gap-3 px-3 py-2.5 text-left bg-white hover:bg-amber/5 transition"
              :disabled="startingChat"
              @click="startChatWith(person.user_id)"
            >
              <UserAvatar
                :src="person.avatar"
                :name="person.full_name"
                size-class="size-9"
                text-class="text-xs"
                fallback-class="bg-midnight text-white"
              />
              <div class="min-w-0">
                <p class="flex min-w-0 items-center gap-1.5">
                  <span class="text-sm font-semibold text-midnight truncate">{{ person.full_name }}</span>
                  <ProviderBadge :badge="person.badge" compact />
                </p>
                <p class="text-xs text-slate-500 truncate">{{ person.location || 'Provider' }}</p>
              </div>
            </button>
          </div>
        </div>
        <DialogFooter>
          <DialogClose as-child>
            <Button type="button" variant="outline">Cancel</Button>
          </DialogClose>
        </DialogFooter>
      </DialogContent>
    </Dialog>

    <!-- New group (UI ready; backend groups not yet available) -->
    <Dialog v-model:open="showNewGroup">
      <DialogContent class="sm:max-w-[440px]">
        <DialogHeader>
          <DialogTitle>New group</DialogTitle>
          <DialogDescription>
            Create a shared conversation with multiple people.
          </DialogDescription>
        </DialogHeader>
        <div class="space-y-3 py-1">
          <div>
            <label class="text-xs font-semibold text-slate-500 uppercase tracking-wide">Group name</label>
            <input
              v-model="groupName"
              class="mt-1.5 w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm text-midnight placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-amber/25 focus:border-amber/60"
              placeholder="e.g. Kitchen remodel crew"
              type="text"
            />
          </div>
          <div class="relative">
            <span
              class="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 text-[18px]"
            >search</span>
            <input
              v-model="groupPeopleQuery"
              class="w-full rounded-xl border border-slate-200 bg-white pl-9 pr-3 py-2.5 text-sm text-midnight placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-amber/25 focus:border-amber/60"
              placeholder="Add people…"
              type="search"
              @input="onGroupPeopleSearch"
            />
          </div>
          <div
            v-if="groupSelected.length"
            class="flex flex-wrap gap-1.5"
          >
            <span
              v-for="p in groupSelected"
              :key="p.user_id"
              class="inline-flex items-center gap-1 rounded-full bg-amber/15 text-midnight text-xs font-medium pl-2.5 pr-1 py-1"
            >
              {{ p.full_name }}
              <button
                type="button"
                class="size-5 rounded-full hover:bg-amber/30 flex items-center justify-center text-midnight"
                @click="toggleGroupMember(p)"
              >
                <span class="material-symbols-outlined text-[12px]">close</span>
              </button>
            </span>
          </div>
          <div class="max-h-48 overflow-y-auto rounded-xl border border-slate-200 bg-slate-50/50 divide-y divide-slate-200">
            <SkeletonList v-if="groupPeopleLoading" :rows="3" avatar-class="size-8" row-class="bg-white px-3 py-2.5" />
            <button
              v-for="person in groupPeopleResults"
              :key="person.user_id"
              type="button"
              class="w-full flex items-center gap-3 px-3 py-2.5 text-left bg-white hover:bg-amber/5 transition"
              @click="toggleGroupMember(person)"
            >
              <UserAvatar
                :src="person.avatar"
                :name="person.full_name"
                size-class="size-8"
                text-class="text-xs"
                fallback-class="bg-midnight text-white"
              />
              <p class="flex min-w-0 flex-1 items-center gap-1.5">
                <span class="text-sm font-medium text-midnight truncate">{{ person.full_name }}</span>
                <ProviderBadge :badge="person.badge" compact />
              </p>
              <span
                class="material-symbols-outlined text-[18px]"
                :class="isGroupSelected(person.user_id) ? 'text-amber' : 'text-slate-400'"
              >
                {{ isGroupSelected(person.user_id) ? 'check_circle' : 'circle' }}
              </span>
            </button>
          </div>
          <p class="text-xs text-slate-500 leading-relaxed">
            Group chats are almost ready — you can set this up now, and we’ll enable them as soon as the backend ships.
          </p>
        </div>
        <DialogFooter>
          <DialogClose as-child>
            <Button type="button" variant="outline">Cancel</Button>
          </DialogClose>
          <Button
            type="button"
            variant="default"
            :disabled="!groupName.trim() || groupSelected.length < 2"
            @click="createGroupStub"
          >
            Create group
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  </AppLayout>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import ProviderBadge from '@/components/ProviderBadge.vue'
import SkeletonList from '@/components/skeleton/SkeletonList.vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { onClickOutside } from '@vueuse/core'
import { toast } from 'vue-sonner'
import { useAuthStore } from '@/stores/auth'
import { useMessagingStore } from '@/stores/messaging'
import { useProfilesStore } from '@/stores/profiles'
import type { Conversation, Message, MessageAttachment, MessageReplyPreview } from '@/services/messaging'
import { contractsService, type Contract } from '@/services/contracts'
import { profilesService, type PublicProvider } from '@/services/profiles'
import AppLayout from '@/components/AppLayout.vue'
import UserAvatar from '@/components/UserAvatar.vue'
import MiniPager from '@/components/MiniPager.vue'
import EmojiPicker from '@/components/EmojiPicker.vue'
import Button from '@/components/ui/Button.vue'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogClose,
} from '@/components/ui/dialog'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const messagingStore = useMessagingStore()
const profilesStore = useProfilesStore()

const selectedConversation = ref<string | null>(null)
const messageForm = ref({ content: '' })
const sendingMessage = ref(false)
const searchQuery = ref('')
const pendingFiles = ref<File[]>([])
const fileInputRef = ref<HTMLInputElement | null>(null)
const messagesScrollRef = ref<HTMLElement | null>(null)

const composerRef = ref<HTMLTextAreaElement | null>(null)
/** Details panel (xl screens only); user can hide it to widen the thread. */
const detailsOpen = ref(true)

const menuItemClass =
  'w-full flex items-center gap-2.5 px-3 py-2 text-left text-sm font-medium text-midnight hover:bg-slate-50'
const asideHeadingClass = 'text-xs font-semibold text-slate-500 mb-2'

const composeMenuOpen = ref(false)
const composeMenuRef = ref<HTMLElement | null>(null)
onClickOutside(composeMenuRef, () => {
  composeMenuOpen.value = false
})

const showNewChat = ref(false)
const peopleQuery = ref('')
const peopleResults = ref<PublicProvider[]>([])
const peopleLoading = ref(false)
const startingChat = ref(false)
let peopleSearchTimer: ReturnType<typeof setTimeout> | null = null

const showNewGroup = ref(false)
const groupName = ref('')
const groupPeopleQuery = ref('')
const groupPeopleResults = ref<PublicProvider[]>([])
const groupPeopleLoading = ref(false)
const groupSelected = ref<PublicProvider[]>([])
let groupSearchTimer: ReturnType<typeof setTimeout> | null = null

const validConversations = computed(() => {
  const list = Array.isArray(messagingStore.conversations) ? messagingStore.conversations : []
  const filtered = list.filter((c): c is Conversation => c != null && c.id != null)
  if (!searchQuery.value.trim()) return filtered
  const q = searchQuery.value.toLowerCase()
  return filtered.filter(
    (c) =>
      getConversationDisplayName(c).toLowerCase().includes(q) ||
      (c.last_message?.content ?? '').toLowerCase().includes(q)
  )
})

const activeConversation = computed(() => {
  if (!selectedConversation.value) return null
  return (
    messagingStore.conversations.find((c) => c.id === selectedConversation.value) ||
    messagingStore.currentConversation
  )
})

/** Employers chat with providers, so the peer's name opens their public provider profile. */
const peerProfileLink = computed(() => {
  const peerId = activeConversation.value?.other_participant?.id
  if (!peerId || isGroupChat.value || !authStore.isClient) return null
  return `/providers/${peerId}`
})

/** Start a contract with this provider (prefilled with the chat's job when there is one). */
const newContractLink = computed(() => {
  const conv = activeConversation.value
  const peerId = conv?.other_participant?.id
  if (!peerId || isGroupChat.value || !authStore.isClient) return null
  const query: Record<string, string> = { new: '1', provider: peerId }
  if (conv?.job) query.job = conv.job
  return { path: '/contracts', query }
})

const peerIsOnline = computed(
  () => Boolean(activeConversation.value?.other_participant?.is_online)
)

const peerPresenceLabel = computed(() => {
  const peer = activeConversation.value?.other_participant
  if (!peer) return 'Offline'
  if (peer.is_online) return 'Online'
  if (peer.last_seen_at) return `Last seen ${formatLastSeen(peer.last_seen_at)}`
  return 'Offline'
})

const canSend = computed(
  () =>
    Boolean(selectedConversation.value) &&
    !sendingMessage.value &&
    (Boolean(messageForm.value.content?.trim()) || pendingFiles.value.length > 0)
)

const ASIDE_PAGE_SIZE = 5

/** Group chats will expose participants/is_group; until then treat as 1:1. */
const isGroupChat = computed(() => {
  const c = activeConversation.value
  if (!c) return false
  if ((c as { is_group?: boolean }).is_group) return true
  return Array.isArray(c.participants) && c.participants.length > 2
})

const peerContractsAll = ref<Contract[]>([])
const peerContractsLoading = ref(false)
const peerContractsPageNum = ref(1)

const peerContractsTotalPages = computed(() =>
  Math.max(1, Math.ceil(peerContractsAll.value.length / ASIDE_PAGE_SIZE))
)
const peerContractsPage = computed(() => {
  const start = (peerContractsPageNum.value - 1) * ASIDE_PAGE_SIZE
  return peerContractsAll.value.slice(start, start + ASIDE_PAGE_SIZE)
})

const threadAttachments = computed(() => {
  const out: MessageAttachment[] = []
  const seen = new Set<string>()
  for (const msg of messagingStore.messages) {
    for (const att of msg.attachments ?? []) {
      if (!att?.id || seen.has(att.id)) continue
      seen.add(att.id)
      out.push(att)
    }
  }
  return out.reverse()
})

const filesPageNum = ref(1)
const filesTotalPages = computed(() =>
  Math.max(1, Math.ceil(threadAttachments.value.length / ASIDE_PAGE_SIZE))
)
const filesPage = computed(() => {
  const start = (filesPageNum.value - 1) * ASIDE_PAGE_SIZE
  return threadAttachments.value.slice(start, start + ASIDE_PAGE_SIZE)
})

type AsideMember = { id: string; name: string; avatar?: string | null }

const groupMembersAll = computed((): AsideMember[] => {
  const c = activeConversation.value
  if (!c) return []
  const members: AsideMember[] = []
  const seen = new Set<string>()
  const push = (id?: string, name?: string, avatar?: string | null) => {
    if (!id || seen.has(id)) return
    seen.add(id)
    members.push({ id, name: name || 'Member', avatar: avatar ?? null })
  }
  if (c.other_participant?.id) {
    push(
      c.other_participant.id,
      c.other_participant.name || c.other_participant.email,
      c.other_participant.avatar
    )
  }
  if (authStore.user?.id) {
    const me = authStore.user
    push(
      me.id,
      [me.first_name, me.last_name].filter(Boolean).join(' ') || me.email,
      profilesStore.profile?.avatar ?? null
    )
  }
  for (const pid of c.participants ?? []) {
    push(pid, pid === authStore.user?.id ? 'You' : undefined)
  }
  return members
})

const groupMembersPageNum = ref(1)
const groupMembersTotalPages = computed(() =>
  Math.max(1, Math.ceil(groupMembersAll.value.length / ASIDE_PAGE_SIZE))
)
const groupMembersPage = computed(() => {
  const start = (groupMembersPageNum.value - 1) * ASIDE_PAGE_SIZE
  return groupMembersAll.value.slice(start, start + ASIDE_PAGE_SIZE)
})

async function loadPeerContracts(peerId: string) {
  peerContractsLoading.value = true
  peerContractsPageNum.value = 1
  try {
    const me = authStore.user?.id
    // Prefer API counterparty filters when role is clear; otherwise load my contracts and filter.
    let results: Contract[] = []
    if (authStore.isClient && !authStore.isProvider) {
      const res = await contractsService.list({ provider: peerId, page_size: 50 })
      results = res.data.results ?? []
    } else if (authStore.isProvider && !authStore.isClient) {
      const res = await contractsService.list({ client: peerId, page_size: 50 })
      results = res.data.results ?? []
    } else {
      const res = await contractsService.list({ page_size: 50 })
      results = (res.data.results ?? []).filter(
        (c) =>
          (c.client === peerId || c.provider === peerId) &&
          (c.client === me || c.provider === me)
      )
    }
    peerContractsAll.value = results
  } catch {
    peerContractsAll.value = []
  } finally {
    peerContractsLoading.value = false
  }
}

function getConversationDisplayName(conv: Conversation): string {
  if (conv.other_participant?.name) return conv.other_participant.name
  if (conv.other_participant?.email) return conv.other_participant.email
  const names = [conv.participant1_name, conv.participant2_name].filter(Boolean)
  if (names.length) return names.join(', ')
  return 'Conversation'
}

function conversationPreview(conv: Conversation): string {
  const content = conv.last_message?.content?.trim()
  if (!content) return conv.last_message ? 'Sent an attachment' : 'No messages yet'
  const mine = conv.last_message?.sender_email && conv.last_message.sender_email === authStore.user?.email
  return mine ? `You: ${content}` : content
}

function hasUnread(conv: Conversation) {
  return (conv.unread_count ?? 0) > 0
}

function conversationTime(conv: Conversation) {
  return conv.last_message?.created_at || conv.last_message_at || conv.updated_at
}

function isSameDay(a: Date, b: Date) {
  return a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate()
}

/** Compact inbox timestamp: time today, weekday this week, otherwise date. */
function formatListTime(dateString?: string) {
  if (!dateString) return ''
  const date = new Date(dateString)
  if (Number.isNaN(date.getTime())) return ''
  const now = new Date()
  if (isSameDay(date, now)) return date.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' })
  const yesterday = new Date(now)
  yesterday.setDate(now.getDate() - 1)
  if (isSameDay(date, yesterday)) return 'Yesterday'
  if (now.getTime() - date.getTime() < 6 * 86400000) return date.toLocaleDateString([], { weekday: 'short' })
  return date.toLocaleDateString([], { month: 'short', day: 'numeric' })
}

function formatDayLabel(date: Date) {
  const now = new Date()
  if (isSameDay(date, now)) return 'Today'
  const yesterday = new Date(now)
  yesterday.setDate(now.getDate() - 1)
  if (isSameDay(date, yesterday)) return 'Yesterday'
  return date.toLocaleDateString([], {
    weekday: 'long',
    month: 'long',
    day: 'numeric',
    year: date.getFullYear() === now.getFullYear() ? undefined : 'numeric',
  })
}

type ThreadItem =
  | { kind: 'day'; key: string; label: string }
  | { kind: 'msg'; key: string; message: Message; mine: boolean; firstInGroup: boolean; lastInGroup: boolean }

/** Messages from the same sender within 5 minutes are grouped; a divider marks each new day. */
const GROUP_WINDOW_MS = 5 * 60 * 1000
const messageItems = computed((): ThreadItem[] => {
  const msgs = messagingStore.messages
  const items: ThreadItem[] = []
  msgs.forEach((message, i) => {
    const date = new Date(message.created_at)
    const prev = msgs[i - 1]
    const next = msgs[i + 1]
    const prevDate = prev ? new Date(prev.created_at) : null
    const nextDate = next ? new Date(next.created_at) : null
    const newDay = !prevDate || !isSameDay(prevDate, date)
    if (newDay) items.push({ kind: 'day', key: `day-${message.id}`, label: formatDayLabel(date) })
    const continuesPrev =
      !newDay && !!prev && prev.sender === message.sender && date.getTime() - prevDate!.getTime() < GROUP_WINDOW_MS
    const continuesNext =
      !!next &&
      next.sender === message.sender &&
      isSameDay(date, nextDate!) &&
      nextDate!.getTime() - date.getTime() < GROUP_WINDOW_MS
    items.push({
      kind: 'msg',
      key: message.id,
      message,
      mine: isMine(message),
      firstInGroup: !continuesPrev,
      lastInGroup: !continuesNext,
    })
  })
  return items
})

function autoGrow() {
  const el = composerRef.value
  if (!el) return
  el.style.height = 'auto'
  el.style.height = `${Math.min(el.scrollHeight, 160)}px`
}

function formatTime(dateString: string) {
  const date = new Date(dateString)
  return date.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' })
}

function formatLastSeen(dateString: string) {
  const date = new Date(dateString)
  if (Number.isNaN(date.getTime())) return 'recently'
  const now = Date.now()
  const diffMs = Math.max(0, now - date.getTime())
  const mins = Math.floor(diffMs / 60000)
  if (mins < 1) return 'just now'
  if (mins < 60) return `${mins}m ago`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h ago`
  const days = Math.floor(hours / 24)
  if (days < 7) return `${days}d ago`
  return date.toLocaleDateString([], { month: 'short', day: 'numeric' })
}

function formatFileSize(bytes: number) {
  if (!bytes || bytes < 1024) return `${bytes || 0} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

function attachmentIcon(hint: string) {
  const h = (hint || '').toLowerCase()
  if (h.includes('image') || /\.(png|jpe?g|gif|webp|svg)$/.test(h)) return 'image'
  if (h.includes('pdf') || h.endsWith('.pdf')) return 'picture_as_pdf'
  if (h.includes('video')) return 'movie'
  return 'draft'
}

function isMine(message: Message) {
  return String(message.sender) === String(authStore.user?.id)
}

// ---- Avatars --------------------------------------------------------------
const myName = computed(
  () => profilesStore.profile?.full_name || authStore.user?.email || 'You',
)
const myAvatar = computed(
  () => profilesStore.profile?.avatar || (authStore.user as { avatar?: string } | null)?.avatar || null,
)

function avatarFor(item: { mine: boolean; message: Message }) {
  if (item.mine) return myAvatar.value
  // 1:1 chats: the peer's photo from the conversation. Group chats have no per-sender photo yet.
  return isGroupChat.value ? null : activeConversation.value?.other_participant?.avatar || null
}

function nameFor(item: { mine: boolean; message: Message }) {
  if (item.mine) return myName.value
  return (
    item.message.sender_name ||
    (activeConversation.value ? getConversationDisplayName(activeConversation.value) : '') ||
    item.message.sender_email ||
    '?'
  )
}

// ---- Emoji ----------------------------------------------------------------
const showEmoji = ref(false)
const emojiRef = ref<HTMLElement | null>(null)
onClickOutside(emojiRef, () => {
  showEmoji.value = false
})

function insertEmoji(emoji: string) {
  const el = composerRef.value
  const text = messageForm.value.content || ''
  const start = el?.selectionStart ?? text.length
  const end = el?.selectionEnd ?? text.length
  messageForm.value.content = text.slice(0, start) + emoji + text.slice(end)
  nextTick(() => {
    if (!el) return
    el.focus()
    const caret = start + emoji.length
    el.setSelectionRange(caret, caret)
    autoGrow()
  })
}

const EMOJI_ONLY = /^(?:\p{Extended_Pictographic}|\p{Emoji_Component}|\u200d|\ufe0f|\s)+$/u
/** Short emoji-only messages render large, without a bubble. */
function isEmojiOnly(message: Message) {
  const text = (message.content || '').trim()
  if (!text || message.attachments?.length || message.reply_preview || message.is_forwarded) return false
  if (!EMOJI_ONLY.test(text) || /\d/.test(text)) return false
  return Array.from(text.replace(/\s/g, '')).filter((c) => /\p{Extended_Pictographic}/u.test(c)).length <= 3
}

// ---- Message actions --------------------------------------------------------
const msgActionClass =
  'size-7 rounded-full flex items-center justify-center text-slate-400 hover:bg-slate-200 hover:text-midnight transition-colors'
const activeActionsId = ref<string | null>(null)
const highlightedId = ref<string | null>(null)

/** Tap a bubble on touch screens to reveal its actions (no hover there). */
function toggleActions(id: string) {
  activeActionsId.value = activeActionsId.value === id ? null : id
}

async function copyMessage(message: Message) {
  try {
    await navigator.clipboard.writeText(message.content || '')
    toast.success('Copied')
  } catch {
    toast.error('Could not copy')
  }
  activeActionsId.value = null
}

// Reply
const replyingTo = ref<Message | null>(null)

function startReply(message: Message) {
  replyingTo.value = message
  activeActionsId.value = null
  nextTick(() => composerRef.value?.focus())
}

/** "You replied to Sam" / "Sam replied to you" / "You replied to yourself". */
function replyCaption(mine: boolean, preview: MessageReplyPreview) {
  const quotedMine = !!preview.sender && String(preview.sender) === String(authStore.user?.id)
  const peer = activeConversation.value ? getConversationDisplayName(activeConversation.value) : ''
  if (mine) return quotedMine ? 'You replied to yourself' : `You replied to ${preview.sender_name || peer}`
  if (quotedMine) return `${isGroupChat.value ? 'Replied' : peer + ' replied'} to you`
  return isGroupChat.value ? `Replied to ${preview.sender_name}` : `${peer} replied to themselves`
}

let highlightTimer: ReturnType<typeof setTimeout> | null = null
function scrollToMessage(id: string) {
  const el = document.getElementById(`msg-${id}`)
  if (!el) {
    toast('That message is further back in the chat')
    return
  }
  el.scrollIntoView({ behavior: 'smooth', block: 'center' })
  highlightedId.value = id
  if (highlightTimer) clearTimeout(highlightTimer)
  highlightTimer = setTimeout(() => (highlightedId.value = null), 1600)
}

// Forward
const showForward = ref(false)
const forwardingMessage = ref<Message | null>(null)
const forwardQuery = ref('')
const forwardingTo = ref<string | null>(null)
const forwardedTo = ref(new Set<string>())

const forwardTargets = computed(() => {
  const q = forwardQuery.value.trim().toLowerCase()
  return validConversations.value.filter(
    (c) => !q || getConversationDisplayName(c).toLowerCase().includes(q),
  )
})

function openForward(message: Message) {
  forwardingMessage.value = message
  forwardQuery.value = ''
  forwardedTo.value = new Set()
  showForward.value = true
  activeActionsId.value = null
}

async function forwardTo(conv: Conversation) {
  const message = forwardingMessage.value
  if (!message || forwardingTo.value) return
  forwardingTo.value = conv.id
  try {
    await messagingStore.forwardMessage(conv.id, message.id)
    forwardedTo.value = new Set([...forwardedTo.value, conv.id])
    if (conv.id === selectedConversation.value) await scrollToBottom()
  } catch {
    toast.error('Could not forward the message')
  } finally {
    forwardingTo.value = null
  }
}

// ---- Delivery status ------------------------------------------------------
type DeliveryState = 'sending' | 'sent' | 'delivered' | 'read'

function deliveryState(message: Message): DeliveryState {
  if (String(message.id).startsWith('temp-')) return 'sending'
  if (message.read_at || message.is_read) return 'read'
  if (message.delivered_at) return 'delivered'
  return 'sent'
}

const DELIVERY_META: Record<DeliveryState, { icon: string; cls: string; label: string }> = {
  sending: { icon: 'schedule', cls: 'text-slate-300', label: 'Sending' },
  sent: { icon: 'check', cls: 'text-slate-400', label: 'Sent' },
  delivered: { icon: 'done_all', cls: 'text-slate-400', label: 'Delivered' },
  read: { icon: 'done_all', cls: 'text-sky-500', label: 'Seen' },
}

function statusMeta(message: Message) {
  const state = deliveryState(message)
  return { state, ...DELIVERY_META[state] }
}

const lastMineId = computed(() => {
  const list = messagingStore.messages
  for (let i = list.length - 1; i >= 0; i--) if (isMine(list[i])) return list[i].id
  return null
})
function isLastMine(message: Message) {
  return message.id === lastMineId.value
}

async function scrollToBottom() {
  await nextTick()
  const el = messagesScrollRef.value
  if (el) el.scrollTop = el.scrollHeight
}

async function openConversation(id: string) {
  if (selectedConversation.value !== id) {
    replyingTo.value = null
    activeActionsId.value = null
  }
  selectedConversation.value = id
  // Messages arriving in this chat are read on sight — no unread badge for them.
  messagingStore.setViewingConversation(id)
  peerContractsPageNum.value = 1
  filesPageNum.value = 1
  groupMembersPageNum.value = 1
  await messagingStore.fetchConversation(id)
  await messagingStore.markAsRead(id)
  await messagingStore.connectChat(id)
  const peerId = messagingStore.currentConversation?.other_participant?.id
  if (peerId && !isGroupChat.value) {
    await loadPeerContracts(peerId)
  } else {
    peerContractsAll.value = []
  }
  await scrollToBottom()
}

async function selectConversation(id: string) {
  if (id !== selectedConversation.value) {
    await router.push({ name: 'conversation', params: { id } })
  }
  await openConversation(id)
}

function onFilesPicked(event: Event) {
  const input = event.target as HTMLInputElement
  const files = Array.from(input.files || [])
  if (!files.length) return
  const next = [...pendingFiles.value, ...files].slice(0, 5)
  pendingFiles.value = next
  input.value = ''
}

function removePendingFile(index: number) {
  pendingFiles.value = pendingFiles.value.filter((_, i) => i !== index)
}

async function handleSendMessage() {
  if (!selectedConversation.value || !canSend.value || sendingMessage.value) return
  const content = messageForm.value.content?.trim() || ''
  const files = [...pendingFiles.value]
  if (!content && !files.length) return
  const replyTo = replyingTo.value
  messageForm.value.content = ''
  pendingFiles.value = []
  replyingTo.value = null
  showEmoji.value = false
  sendingMessage.value = true
  await nextTick()
  autoGrow()
  try {
    const pending = messagingStore.sendChatMessage(selectedConversation.value, content, files, replyTo)
    await scrollToBottom()
    await pending
    await scrollToBottom()
  } catch {
    messageForm.value.content = content
    pendingFiles.value = files
    replyingTo.value = replyTo
  } finally {
    sendingMessage.value = false
  }
}

function openNewChat() {
  composeMenuOpen.value = false
  showNewChat.value = true
  peopleQuery.value = ''
  peopleResults.value = []
}

function openNewGroup() {
  composeMenuOpen.value = false
  showNewGroup.value = true
  groupName.value = ''
  groupPeopleQuery.value = ''
  groupPeopleResults.value = []
  groupSelected.value = []
}

async function searchPeople(query: string, target: 'chat' | 'group') {
  const q = query.trim()
  if (target === 'chat') peopleLoading.value = true
  else groupPeopleLoading.value = true
  try {
    const res = await profilesService.listPublicProviders({
      q: q || undefined,
      page_size: 20,
    })
    const data = res.data
    const results = Array.isArray(data) ? data : data.results || []
    if (target === 'chat') peopleResults.value = results
    else groupPeopleResults.value = results
  } catch {
    if (target === 'chat') peopleResults.value = []
    else groupPeopleResults.value = []
  } finally {
    if (target === 'chat') peopleLoading.value = false
    else groupPeopleLoading.value = false
  }
}

function onPeopleSearch() {
  if (peopleSearchTimer) clearTimeout(peopleSearchTimer)
  peopleSearchTimer = setTimeout(() => searchPeople(peopleQuery.value, 'chat'), 280)
}

function onGroupPeopleSearch() {
  if (groupSearchTimer) clearTimeout(groupSearchTimer)
  groupSearchTimer = setTimeout(() => searchPeople(groupPeopleQuery.value, 'group'), 280)
}

function isGroupSelected(userId: string) {
  return groupSelected.value.some((p) => p.user_id === userId)
}

function toggleGroupMember(person: PublicProvider) {
  if (isGroupSelected(person.user_id)) {
    groupSelected.value = groupSelected.value.filter((p) => p.user_id !== person.user_id)
  } else {
    groupSelected.value = [...groupSelected.value, person]
  }
}

async function startChatWith(userId: string) {
  if (!userId || startingChat.value) return
  startingChat.value = true
  try {
    const conv = await messagingStore.createConversation({ participant2_id: userId })
    showNewChat.value = false
    if (conv?.id) {
      await selectConversation(conv.id)
      await messagingStore.fetchConversations()
    }
  } catch (err: any) {
    toast.error(err?.response?.data?.detail || 'Could not start chat')
  } finally {
    startingChat.value = false
  }
}

function createGroupStub() {
  toast.success('Group chats coming soon', {
    description: 'We’ll enable group rooms as soon as the backend is ready.',
  })
  showNewGroup.value = false
}

function getConversationIdFromRoute(): string | undefined {
  const p = route.params.id
  const id = Array.isArray(p) ? p[0] : p
  return typeof id === 'string' ? id : undefined
}

onMounted(async () => {
  try {
    await messagingStore.fetchConversations()
  } catch (error) {
    console.error('Error fetching conversations:', error)
  }
  const id = getConversationIdFromRoute()
  if (id) {
    await openConversation(id)
    return
  }
  // On phones the inbox is its own screen, so don't jump straight into a chat.
  const first = validConversations.value[0]
  if (first?.id && window.matchMedia('(min-width: 768px)').matches) {
    await selectConversation(first.id)
  }
})

/** Messages that arrived while the tab was in the background count as unread until you come back. */
function onVisibilityChange() {
  if (document.visibilityState === 'visible' && selectedConversation.value) {
    void messagingStore.markAsRead(selectedConversation.value)
  }
}
document.addEventListener('visibilitychange', onVisibilityChange)

onUnmounted(() => {
  document.removeEventListener('visibilitychange', onVisibilityChange)
  messagingStore.setViewingConversation(null)
  messagingStore.disconnectChat()
  if (peopleSearchTimer) clearTimeout(peopleSearchTimer)
  if (groupSearchTimer) clearTimeout(groupSearchTimer)
})

watch(
  () => getConversationIdFromRoute(),
  async (id, prev) => {
    if (id && id !== prev) {
      await openConversation(id)
      return
    }
    if (!id && prev) {
      selectedConversation.value = null
      messagingStore.setViewingConversation(null)
      messagingStore.disconnectChat()
    }
  }
)

watch(
  () => messagingStore.messages.length,
  () => {
    void scrollToBottom()
  }
)
</script>
