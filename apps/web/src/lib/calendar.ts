/** Google Calendar's own "new event" page, filled in. It gets the title, the time and our page; never the goal or the room. */
export function googleCalendarLink(event: { title: string; start: string; end: string; page: string }): string {
  const stamp = (iso: string) => new Date(iso).toISOString().replace(/[-:]|\.\d{3}/g, "");
  const query = new URLSearchParams({
    action: "TEMPLATE",
    text: event.title,
    dates: `${stamp(event.start)}/${stamp(event.end)}`,
    details: event.page,
  });
  return `https://calendar.google.com/calendar/render?${query}`;
}
