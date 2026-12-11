# Accessibility Checklist

> Chủ sở hữu: Rei.

Rules say how to build. Checks say what a person still has to look at before handoff. Anything a tool settles is not here; those rules belong to the interface lint layer.

## Rules

**1. Pick the element by intent, not by shape.**

- **1.1** An action is a button.
- **1.2** Going somewhere is a link with a destination.
- **1.3** One choice out of a few is a select or a radio group.
- **1.4** On and off for one item is a checkbox.

**2. Every control has a name.**

- **2.1** An input has a visible label tied to its own field.
- **2.2** A placeholder is not a label.
- **2.3** A name is hidden only when there is no visible text — an icon-only button, a search box in the header.
- **2.4** When visible text exists, the accessible name contains that text; `aria-label` never replaces it.
- **2.5** Several regions of the same kind on one page need names that tell them apart.
- **2.6** In a repeated list, each row's control carries its own identity.
- **2.7** A field with a known purpose exposes it through `autocomplete`.

**3. Images.**

- **3.1** An informative image carries `alt` that states what it conveys. An image inside a link or button states the action, not the picture.
- **3.2** A decorative image gets `alt=""`, not a missing attribute.
- **3.3** Text stays real text, not baked into an image. A logo is the exception.

**4. Announce changes the user did not ask for.**

- **4.1** The announcing region sits in the DOM, empty, before the change happens.
- **4.2** A save or a load is announced at the next pause (`role="status"`).
- **4.3** A blocking error is announced at once (`role="alert"`).
- **4.4** Never let a change happen in silence.

**5. A dialog keeps the user inside it.**

- **5.1** Use the dialog the platform provides instead of a hand-built overlay.
- **5.2** It carries a title so it is announced.
- **5.3** It keeps focus inside while open.
- **5.4** It returns focus to whatever opened it on close.

**6. Focus is always visible and in a sane order.**

- **6.1** Never remove the outline.
- **6.2** Source order follows the reading order.
- **6.3** A skip link jumps past repeated navigation on the first Tab.
- **6.4** A sticky header or footer never covers the element that has focus.

**7. Color is never the only signal.**

- **7.1** State carries text or an icon as well.
- **7.2** Required fields say so in text, not only by color.
- **7.3** Errors carry an icon or text as well as color.
- **7.4** Links are distinguishable without color.

**8. Nothing plays or flashes on its own.**

- **8.1** Media starts only on request.
- **8.2** Content that runs longer than five seconds can be paused, stopped or hidden.
- **8.3** Nothing blinks more than three times a second.

## Checks

Run these on the built screen, not on the source. Use Tab without a mouse, a screen reader, and 200% zoom.

- [ ] The skip link appears on the first Tab press.
- [ ] Tab alone reaches and operates every control.
- [ ] Focus order matches what the eye sees.
- [ ] Focus is always visible; no outline was removed.
- [ ] Custom widgets follow the platform key map: Space activates, arrow keys move within menus, tabs, radio groups and comboboxes, Escape closes overlays and popups.
- [ ] Focus can always leave a component.
- [ ] The focused control is never hidden under a sticky bar.
- [ ] A dialog keeps focus inside while open and returns it to what opened it.
- [ ] Button and link text says what happens; none reads "Click here".
- [ ] `alt` on an informative image says what the image conveys.
- [ ] Dynamic changes are announced; nothing changes in silence.
- [ ] Required and error states are not carried by color alone.
- [ ] Error text names the problem and sits with its field.
- [ ] Submit errors are collected, announced and focusable.
- [ ] UI components keep 3:1 contrast against adjacent colors, including borders, focus rings and state changes.
- [ ] Layout survives 200% zoom without overlap or cut text.
- [ ] Nothing moves or flashes on its own.
- [ ] Content that runs for more than five seconds can be paused or hidden.
- [ ] Links are distinguishable from surrounding text without color alone.
- [ ] Touch targets are at least 24×24px, or sit in 24px of clear space; inline links in a sentence are exempt, and 44×44px is for finger use.
