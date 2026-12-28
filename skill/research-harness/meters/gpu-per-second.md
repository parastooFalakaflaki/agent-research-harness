# Meter: compute billed by time

For services that bill a machine or container by the second or hour, with or without a GPU.

1. **Unit.** Seconds of each resource: GPU, processor cores, memory. Read all three prices; the GPU is not the whole bill.
2. **The pilot measures** seconds per item, split into stages (loading inputs, the model call, post-processing, writing records), peak GPU memory, and start-up time.
3. **Fixed overheads.** Start-up and model loading per job, data download, storage. Idle time while waiting for a machine may or may not be billed; check.
4. **Typical waste and savings.**
   - Computing outputs the experiment never uses. Look for documented switches that skip them.
   - Repeating identical work across conditions that share an input. Compute once, reuse.
   - Memory-saving modes that trade speed for headroom you do not need.
   - Loading data from slow storage on every item. Stage it once on fast storage.
   - A bigger machine than the job needs, or a smaller one that is slower per unit of money. Measure, do not assume.
   - Mixed precision and batching can change results. They go through the pass test like anything else.
5. **Hard stop.** A time limit on every job, set in the job definition, shorter than you can afford. No automatic retries on paid jobs until the failure is understood. A cap on parallel containers. Stop after a run of consecutive failures.
6. **The bill.** Usually visible in the provider's dashboard with some delay. The job's own record of seconds × price is an estimate until checked against it.
7. **Tested on.** Modal, December 2026: one evaluation project, four pilot passes on a 200-item sample, outputs identical at every step. No other provider tested.
