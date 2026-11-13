# Advanced settings of the dynamic assignment

The usual values are suited to most scenarios: change them for a particular study only.

- **Levels of service A to F**: the upper densities of the levels of service A to F, separated by commas (beyond F:
  Q), in the density unit of the scenario type. They only colour the results (*Results* tab) and give the shares of
  people x time per level in the summary.
- **Blocked after (steps)**: number of steps without any movement after which the network is considered blocked
  (for instance two opposite flows stuck in a section): the run stops with the network blocked.
- **Speeds and flow rates depending on the density**: the speed and the flow rate of the sections depend on the
  density, with the flow / density curves of the *Dynamic behaviour* module. Unticked: constant speed and flow rate.
  Needs at least one curve.
- **Smooth the demand profiles**: the demand varies linearly within each interval of the profiles. Unticked: it is
  constant within each interval.
- **Profiles given as arrivals**: the profiles give the arrivals at the destinations: each path leaves earlier by
  its walk time. The same option as *Arrivals* in the *Profiles* tab.
- **Vehicle length** (cars scenarios): average length of a vehicle in a queue, gap included: the max density of a
  section is one vehicle per lane every this length.
