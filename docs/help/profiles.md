# Profiles

> **Dynamic assignment only.** The profiles say *when* the demand enters the network: they are used by the
> dynamic assignment, not by the static assignment (route choice and static volumes). If you only run static
> assignments, you can ignore this tab and the *OD profiles* tab.

A profile spreads the demand of an OD pair over time: one column per time interval, the share of the demand
entering during the interval, in %. Each OD pair follows one profile, chosen in the *OD profiles* tab.

## Options (first row)

- **Departures / Arrivals**: the profiles give the departures from the origins, or the arrivals at the
  destinations. With *Arrivals*, each path leaves earlier by its walk time so that its demand arrives as
  given (Run tab option *Profiles given as arrivals*, ticked with it).
- **Departures over** (or *Arrivals over*): duration of the profiles, in hours, minutes or seconds.
- **Time step**: duration of each interval (one column each), in the unit of the duration or a smaller one.
  It should not be shorter than the time step of the simulation (Run tab).

Changing the duration or the time step resamples the profiles: each share is spread evenly over its interval.
With a shorter duration, the demand beyond it is lost (its profile then sums to less than 100 %).

## Profiles

- **Profile 0** is always **ASAP**: the whole demand at the start. It is the profile of the OD pairs by default
  and cannot be edited.
- **Add profile** adds a profile of the chosen **Profile type**:
  - *ASAP*: 100 % in the first interval;
  - *Uniform*: the same share in each interval;
  - *Exponential*: decreasing, most of the demand at the start;
  - *Gaussian*: a bell centred on the middle of the duration.
- The values can then be edited: they are **percentages** (type `20` for 20 %, `0.5` for 0.5 %). The **Sum**
  column is green at 100 %, red otherwise.
- **Copy / paste**: select cells and press *Ctrl+C* to paste them in a spreadsheet (as percentages); select a
  cell and press *Ctrl+V* to paste a block of percentages from this cell (profile 0 and the sums are not
  pasted); *Delete* sets the selected cells to 0 %. The *Sum* column is not copied.
- **Right click on a profile id**:
  - *Set to 100 %*: the values scaled to sum to 100 %, keeping their distribution;
  - *Move up* / *Move down*: the profile renumbered (profile 0 stays first);
  - *Delete profile*: the OD pairs following it follow profile 0, the next profiles move up by one.

  The OD profiles follow the new numbers.

## Chart and warnings

The chart shows the profiles (except profile 0) against the time; the splitter between the table and the chart
can be moved. Below, the warnings: profiles used in the *OD profiles* but not defined here (red), profiles defined
here but followed by no OD pair (orange).
