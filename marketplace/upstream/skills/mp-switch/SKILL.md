---
name: mp-switch
description: "The account switcher: moves the seller's own Chrome from one of their Facebook accounts to another with Facebook's Switch accounts menu, confirms which account is active, and checks that Marketplace opens on it before anything is posted or answered. Never types a password. Use for /mp-switch, \"switch Facebook accounts\", \"post this from my other account\", \"which account am I on\", \"go back to my main account\", or when /mp-publish or /negotiator is on the wrong account."
argument-hint: "[the account name, or nothing to see which one is active]"
---

# /mp-switch

Listings and buyer messages belong to the account that posted them. This skill gets Chrome onto the
right one, and proves it, before another skill posts or replies.

It needs Claude in Chrome (see step 2 of /mp-publish for how to get it).

## Accounts, not profiles

Facebook's menu mixes three things. Only one of them can sell:

| In the menu | Marketplace |
| --- | --- |
| A separate Facebook account, under **Switch accounts** | Yes |
| An additional profile on the same account | No: "Additional profiles can't access Marketplace" |
| A Page | No: "Pages can't use Marketplace" |

So picking a name from the profile list doesn't help. Use **Switch accounts**.

## 1. Which account is active?

Open `https://www.facebook.com/marketplace/create/item` and read the name next to "Listing to
Marketplace". That is the account anything would be posted from. If it's already the right one, say
so and stop here.

## 2. Before you switch

- Finish or stop anything half done on the current account: an unsaved listing form is lost.
- Tell the seller first: **switching logs the current account out**, and Facebook will probably ask
  for the other account's password, which only they can type. When this was tried in December 2026 it
  asked in both directions, even with both accounts saved in Chrome. Get their OK, and be sure
  they're at the computer, before you click.
- Never switch while another skill or a `/loop` is using the browser.

## 3. Switch

1. Click the account picture at the top right, then **See all profiles** if it's shown, then
   **Switch accounts**.
2. Read the names. Click the one the seller asked for, once. No clear match? Pick none, list the
   names and ask. If Facebook lands on its login page with the saved accounts on it, click the same
   name there once.
3. **A password, code or "are you human" check:** type nothing. Tell the seller what's on the screen,
   that they need to sign in themselves (and tick the box to save the login), and that Chrome may be
   logged out until they do. Take no screenshots and click nothing until they say they're in.

### Switching often? Use two Chrome profiles

A separate Chrome profile for each account keeps both signed in, so nothing gets logged out. In
Chrome: picture at the top right, then **Add Chrome profile**. The seller signs in to Facebook and
to Claude in Chrome in each one. Then ask which profile to use, and still do step 4. This setup is a
suggestion that hasn't been tried with these skills yet: say so.

## 4. Prove it

Open `https://www.facebook.com/marketplace/create/item` again:

- **The name** matches the account they asked for, letter for letter.
- **The form loads.** If Facebook blocks it, report its exact words.
- **The city** is where the item really is.

Only then carry on with /mp-publish, /negotiator or /mp-relist.

## 5. Keep the accounts straight

- When something is posted, add the account to the listing file:
  `Posted on: Facebook (Kevin's account)` and that listing's own link.
- The same item up on two accounts can sell twice. When one sells, tell the seller to take the other
  down, and say so again when /mp-sales logs it.
- The negotiator only sees the inbox of the active account. Before a pass, check you're on the
  account whose buyers you're answering.
- When the job is done, go back to the account the seller started on, and say which one is active.

## What it's for

Accounts that belong to the seller, or to a real person who asked for their own listing to be
handled. Facebook allows one personal account per person and can remove extra ones, or all of them,
so tell the seller that once if they use two of their own.

It doesn't create accounts, use made-up people, or put an item in a city it isn't in. Asked for
that, say no and offer what does reach more buyers: /mp-crosspost, or a paid ad from their Page.

## The gate

It only changes which account is active. It never types a password, logs in to a new account, saves
or removes an account, or changes a setting. The last line of every run is the active account's name.
