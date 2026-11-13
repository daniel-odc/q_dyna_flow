# Split of the demand between the paths

With the **Multi-paths** algorithm, the demand of each OD pair is split between several paths. The table gives the
share (in %) of the demand on each path; the shares must sum to **100 %**.

- The **first x %** of the demand is assigned to the **shortest path** of the OD pair.
- The **second y %** is assigned to the **2nd shortest path**, and so on.

The *Sum* column checks the total (green at 100 %, red otherwise); the **100 %** button scales the shares to
100 % keeping their proportions. A run needs a sum of 100 %.

The paths are found one after the other: after each share is assigned, the sections it loads are slowed down with
the speed / density curves (*Static behaviour* module), so the next shortest path may avoid them. Without speed /
density curves the speeds do not change and every share takes the same path.

*Example*: with 3 paths, `60 % / 30 % / 10 %` sends 60 % of the demand on the shortest path, 30 % on the next
one and 10 % on the third. If two shares end up on the same path, they are added.

*Max number of paths per OD* sets the number of shares (each new number resets them to equal shares). Values are
typed as percentages (`30` is 30 %).
