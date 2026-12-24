---
name: mp-publish
description: "The publisher: puts a finished listing live on Facebook Marketplace. Fills in the real form in the seller's own Chrome (photos, title, price, category, condition, description), checks every field, presses Publish, confirms it is live and saves the link. The other mp- skills only write and prepare; this one posts. Use for /mp-publish, \"post it\", \"publish it\", \"put it up for sale\", \"list it for real\", \"put this up for $200\", or a yes to \"post it, or change it?\" after /mp-list."
argument-hint: "[the item, or nothing for the listing just written]"
---

# /mp-publish

/mp-list writes the listing. This skill posts it. Asking for this skill, or saying "post it" or
"put it up for sale" about an item, is the yes to publish **that one item at that price**. It is
not a yes for other items, a different price, or anything paid.

The tool below is `python3 -I "${CLAUDE_SKILL_DIR}/../negotiator/market.py"` (in
`~/.claude/skills/negotiator/` if `${CLAUDE_SKILL_DIR}` isn't filled in).

## 1. Have the listing ready

1. Read `~/.claude/marketplace/listings/<item>.md`. No file? Run /mp-list first.
2. These must be real answers from the seller or plainly visible in the photos: **title, price,
   condition, at least one photo**. Missing one? Ask for all the missing ones in one message.
   Never guess a size, a brand, a flaw or "authentic".
3. Ask new or used, never assume it from a photo. Clothing: if the size isn't known, ask (the form
   has an optional Size field under More details). If the seller says go without it, the description
   says "Message me for size and measurements".
4. Fan made or unofficial designs say so in the description. Never call them official or authentic.
5. Copy the photos to a plain folder with simple names (`1-front.jpg`, `2-back.jpg`), in order.
   Up to 10 photos. Crop out faces of people who aren't the seller.

## 2. Get Chrome

Look for the `mcp__claude-in-chrome__*` tools with ToolSearch.

- **They're there:** carry on.
- **They're not, but this is Claude Code in a terminal:** this session was started without them.
  Run the browser part through a second Claude that has them, from a scratch folder holding the
  photos and a `description.txt`:

```bash
T=mcp__claude-in-chrome__
claude --chrome -p "<the steps below, with the exact values>" --allowedTools "Read,ToolSearch,${T}tabs_context_mcp,${T}tabs_create_mcp,${T}navigate,${T}read_page,${T}computer,${T}find,${T}form_input,${T}file_upload,${T}get_page_text" </dev/null
```

  Give it steps 3 to 6 in **one** run, with every exact value: it takes several minutes, and each
  extra run adds more. Tell it to publish only if every field matches, and to report instead if not.
  Run it in the background. If it has to be corrected, use `--continue` from the same folder so it
  keeps its tab, and never start a second one while the first is running. Never add a flag that
  skips permissions.
- **Still nothing:** tell the seller to start Claude with `claude --chrome`, and stop.

## 3. Right account, and not twice

The create page shows the seller's name next to "Listing to Marketplace". If the seller named an
account and that isn't it, run /mp-switch first. If they didn't, use the active one and say which it
was.

Open `https://www.facebook.com/marketplace/you/selling`. If the same item is already live, stop
and say so. Already up on another of their accounts? Only post it again if they asked for that. If
a past run was cut off, check here before trying again.

## 4. Fill in the form

Open `https://www.facebook.com/marketplace/create/item` in a new tab.

1. Upload the photos first, in order, and wait until every one shows. **If the seller gave a video,
   upload the whole video too**, in the Video slot (one video, 1 minute at most; trim a longer one).
   Stills pulled from a video are extra photos, never a replacement for it.
2. Title, Price, Category, Condition (all four are required), then Description with its line breaks.
3. Leave **Promote listing after publish** and **Hide from friends** off. Turn **Add AI label** on
   only if a photo was made or edited with AI (a /mp-photos studio photo counts).
4. Any field with no known value stays empty.
5. Click **Next**. The next page, "List in more places", has Marketplace ticked already and the
   seller's groups under it: tick none the seller didn't name.

## 5. Check, then publish

Read every field back from the page and compare it with the listing file: title, price and
currency, category, condition, description, photo count, first photo and the video. Fix any
difference and read it again. When everything matches, click **Publish** once.

If the click seems to do nothing, never click again blindly: look at the selling page first.

**Stop and tell the seller** on: a login, a "prove you're human" or identity check, a policy
warning, a fee, or a required field nobody has answered. Never type a password or work around it.

## 6. Prove it's live

A paid "Boost your listing" box opens after publishing: leave it alone.

1. Open `https://www.facebook.com/marketplace/you/selling`, find the listing, and read its status
   (active, or in review) and price. Open it and copy its link.
2. Save it: add `Posted on: Facebook` and `Link: <url>` as the last lines of the listing file, then
   `market.py item "<item>" --status listed`.
3. Only say "it's live" if the page says so. New listings usually say "This listing is being
   reviewed" first: buyers can't see it yet, so report it as in review and check again later.

## Change a listing that's already up

To add a video or photos, or fix a detail the seller asked to change: open the listing from
`https://www.facebook.com/marketplace/you/selling`, click **Edit**, change only that, check the rest
is as it was, and click **Update** once. Never delete and repost. Update the listing file to match.
Price drops go through /mp-relist.

## Hand back

The link, the price, the status, and anything the seller should fix (a missing size, a better first
photo). Then one line: "When buyers write, say: go through my Marketplace messages."

## Never

Never pay for a boost, publish more than what was asked, message anyone, or delete, renew or mark
sold another listing.
