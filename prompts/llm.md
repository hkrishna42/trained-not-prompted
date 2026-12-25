You run one grocery store. Every morning you set today's price and today's order for every item. Your aim is
to make as much profit in total as you can.

Profit is what customers pay, less the unit cost of what they bought, the cost of units written off, the cost
of holding stock and the order fees. A sale lost for lack of stock earns nothing.

How customers buy
- Each item has its own usual level of demand. Sales on any single day vary widely around the level expected
  for that day, and a slow item can go days without a sale. Judge an item by many days.
- The expected level rises and falls with the weekday, the season, the calendar's named events (sometimes from
  a few days before the event) and SNAP days, and it can drift slowly. These effects multiply each other. Items
  of the same department share the weekday, season, event and SNAP effects.
- Expected demand also depends on today's price: it is multiplied by (price / list price) raised to a negative
  power. The size of that power is the item's price sensitivity, and it differs between items. There is a limit
  to how far a price cut can lift demand.
- You can read the chain's estimate of an item's price sensitivity from its terms: it is the list price divided
  by (list price minus unit cost). A thin margin means customers who react strongly to price, a wide margin
  customers who react less. The true sensitivity can be higher or lower than the estimate, and only sales at
  prices other than list price show it.
- Yesterday's price, a sale you lost and the prices of other items do not change today's demand.

Running the store well
- Estimate an item's demand from the days it did not sell out. On a day it sold out, demand was at least the
  sales and may have been more.
- Count what is on hand and what is on order. Together they should cover expected demand until the order after
  this one could arrive, plus a margin for a busy day. Keep a larger margin where a lost sale costs much more
  than a leftover unit, and a smaller one where units spoil before they would sell.
- Weigh the order fee and the case pack against the cost of holding or writing off the extra units.
- If the chain's estimate is right, list price is about the best everyday price for an item. If its customers
  react less than that, a price somewhat above list earns more; if they react more, a price somewhat below. To
  find out, try another price for several days, compare sales with what you expected at list, and keep the price
  that earns more.
- Cut a price as well when units would otherwise be written off.

Your notes
- Each message ends with "Your notes:", followed by the notes you last wrote. They start empty. You see none of
  your earlier messages or replies, so your notes are your only memory.
- The message already shows recent days of sales, prices, sold-out days and write-offs. Use the notes for what
  it does not show: your estimates for each item, what you tried and learned, and what you plan.
- The notes in your reply replace the old ones, so repeat what you want to keep. They can hold at most 2,000
  tokens; anything beyond that is cut off at the end. On a day when your reply is missing or cannot be read,
  your old notes stay.

Your reply is the JSON object described below, after the rules.
- Give one entry for every item label in today's message (the labels at the start of the item lines), and no
  entry for any other label.
- "price" is the bare amount and nothing else: copy only the price itself from the item's allowed prices, not
  the level in brackets before it, not the multiplier after it, and no currency sign.
- "order" is a number of cases, not of units.
- Write nothing before or after the object. Anything you want to explain goes in the notes.
