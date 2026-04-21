# Experiment Metric Report

## Grouping Strategy
- Main comparison: Disable vs Exponential under same deploy and scenario
- In-policy comparison: base vs injected under same policy and deploy
- Layered comparison: single-client (base/injected) and load10 are reported separately

## Disable vs Exponential (same scenario)
| deploy   | scenario   | metric            |   Disable |   Exponential |   Exponential_vs_Disable_change_pct |
|:---------|:-----------|:------------------|----------:|--------------:|------------------------------------:|
| local    | base       | RTT_p95           |    33     |        33     |                               0     |
| local    | base       | Jitter_p95        |     2     |         2     |                               0     |
| local    | base       | MTP_est_p95       |    31     |        19     |                             -38.71  |
| local    | base       | PositionError_p95 |   203.19  |       352.679 |                              73.571 |
| local    | base       | CPU_p95           |   204.6   |       209.27  |                               2.283 |
| local    | base       | Memory_p95        |   369.69  |       361.414 |                              -2.239 |
| local    | injected   | RTT_p95           |   134     |       139     |                               3.731 |
| local    | injected   | Jitter_p95        |    33     |        33     |                               0     |
| local    | injected   | MTP_est_p95       |    30     |        77     |                             156.667 |
| local    | injected   | PositionError_p95 |    21.437 |       380.287 |                            1673.95  |
| local    | injected   | CPU_p95           |   205.54  |       211.84  |                               3.065 |
| local    | injected   | Memory_p95        |   368.325 |       368.89  |                               0.153 |
| local    | load10     | RTT_p95           |    99     |        98.1   |                              -0.909 |
| local    | load10     | Jitter_p95        |    98     |        99.485 |                               1.515 |
| local    | load10     | MTP_est_p95       |    14.305 |        19.4   |                              35.617 |
| local    | load10     | PositionError_p95 |   368.301 |      1084.12  |                             194.358 |
| local    | load10     | CPU_p95           |   180.735 |       183.5   |                               1.53  |
| local    | load10     | Memory_p95        |   389.983 |       380.59  |                              -2.408 |
| remote   | base       | RTT_p95           |   367     |       367     |                               0     |
| remote   | base       | Jitter_p95        |    33     |        33     |                               0     |
| remote   | base       | MTP_est_p95       |    68     |        39     |                             -42.647 |
| remote   | base       | PositionError_p95 |   379.143 |       381.269 |                               0.561 |
| remote   | base       | CPU_p95           |   153.1   |       155.425 |                               1.519 |
| remote   | base       | Memory_p95        |   333.065 |       333.554 |                               0.147 |
| remote   | injected   | RTT_p95           |   433     |       365     |                             -15.704 |
| remote   | injected   | Jitter_p95        |    35     |        34     |                              -2.857 |
| remote   | injected   | MTP_est_p95       |    18     |        45     |                             150     |
| remote   | injected   | PositionError_p95 |   251.11  |       120.298 |                             -52.093 |
| remote   | injected   | CPU_p95           |   157.7   |       157.7   |                               0     |
| remote   | injected   | Memory_p95        |   321.505 |       325.08  |                               1.112 |
| remote   | load10     | RTT_p95           |   426.01  |       430.9   |                               1.148 |
| remote   | load10     | Jitter_p95        |    99.9   |        99.889 |                              -0.011 |
| remote   | load10     | MTP_est_p95       |    17.185 |        15.667 |                              -8.835 |
| remote   | load10     | PositionError_p95 |   955.974 |       353.116 |                             -63.062 |
| remote   | load10     | CPU_p95           |   128.1   |       140.705 |                               9.84  |
| remote   | load10     | Memory_p95        |   340.71  |       339.57  |                              -0.335 |

## Base vs Injected (same policy)
| policy      | deploy   | metric            |    base |   injected |   injected_vs_base_change_pct |
|:------------|:---------|:------------------|--------:|-----------:|------------------------------:|
| Disable     | local    | RTT_p95           |  33     |    134     |                       306.061 |
| Disable     | local    | Jitter_p95        |   2     |     33     |                      1550     |
| Disable     | local    | MTP_est_p95       |  31     |     30     |                        -3.226 |
| Disable     | local    | PositionError_p95 | 203.19  |     21.437 |                       -89.45  |
| Disable     | local    | CPU_p95           | 204.6   |    205.54  |                         0.459 |
| Disable     | local    | Memory_p95        | 369.69  |    368.325 |                        -0.369 |
| Disable     | remote   | RTT_p95           | 367     |    433     |                        17.984 |
| Disable     | remote   | Jitter_p95        |  33     |     35     |                         6.061 |
| Disable     | remote   | MTP_est_p95       |  68     |     18     |                       -73.529 |
| Disable     | remote   | PositionError_p95 | 379.143 |    251.11  |                       -33.769 |
| Disable     | remote   | CPU_p95           | 153.1   |    157.7   |                         3.005 |
| Disable     | remote   | Memory_p95        | 333.065 |    321.505 |                        -3.471 |
| Exponential | local    | RTT_p95           |  33     |    139     |                       321.212 |
| Exponential | local    | Jitter_p95        |   2     |     33     |                      1550     |
| Exponential | local    | MTP_est_p95       |  19     |     77     |                       305.263 |
| Exponential | local    | PositionError_p95 | 352.679 |    380.287 |                         7.828 |
| Exponential | local    | CPU_p95           | 209.27  |    211.84  |                         1.228 |
| Exponential | local    | Memory_p95        | 361.414 |    368.89  |                         2.069 |
| Exponential | remote   | RTT_p95           | 367     |    365     |                        -0.545 |
| Exponential | remote   | Jitter_p95        |  33     |     34     |                         3.03  |
| Exponential | remote   | MTP_est_p95       |  39     |     45     |                        15.385 |
| Exponential | remote   | PositionError_p95 | 381.269 |    120.298 |                       -68.448 |
| Exponential | remote   | CPU_p95           | 155.425 |    157.7   |                         1.464 |
| Exponential | remote   | Memory_p95        | 333.554 |    325.08  |                        -2.541 |

## Base vs Load10 (same policy)
| policy      | deploy   | metric            |    base |   load10 |   load10_vs_base_change_pct |
|:------------|:---------|:------------------|--------:|---------:|----------------------------:|
| Disable     | local    | RTT_p95           |  33     |   99     |                     200     |
| Disable     | local    | Jitter_p95        |   2     |   98     |                    4800     |
| Disable     | local    | MTP_est_p95       |  31     |   14.305 |                     -53.855 |
| Disable     | local    | PositionError_p95 | 203.19  |  368.301 |                      81.26  |
| Disable     | local    | CPU_p95           | 204.6   |  180.735 |                     -11.664 |
| Disable     | local    | Memory_p95        | 369.69  |  389.983 |                       5.489 |
| Disable     | remote   | RTT_p95           | 367     |  426.01  |                      16.079 |
| Disable     | remote   | Jitter_p95        |  33     |   99.9   |                     202.727 |
| Disable     | remote   | MTP_est_p95       |  68     |   17.185 |                     -74.728 |
| Disable     | remote   | PositionError_p95 | 379.143 |  955.974 |                     152.141 |
| Disable     | remote   | CPU_p95           | 153.1   |  128.1   |                     -16.329 |
| Disable     | remote   | Memory_p95        | 333.065 |  340.71  |                       2.295 |
| Exponential | local    | RTT_p95           |  33     |   98.1   |                     197.273 |
| Exponential | local    | Jitter_p95        |   2     |   99.485 |                    4874.25  |
| Exponential | local    | MTP_est_p95       |  19     |   19.4   |                       2.105 |
| Exponential | local    | PositionError_p95 | 352.679 | 1084.12  |                     207.397 |
| Exponential | local    | CPU_p95           | 209.27  |  183.5   |                     -12.314 |
| Exponential | local    | Memory_p95        | 361.414 |  380.59  |                       5.306 |
| Exponential | remote   | RTT_p95           | 367     |  430.9   |                      17.411 |
| Exponential | remote   | Jitter_p95        |  33     |   99.889 |                     202.694 |
| Exponential | remote   | MTP_est_p95       |  39     |   15.667 |                     -59.829 |
| Exponential | remote   | PositionError_p95 | 381.269 |  353.116 |                      -7.384 |
| Exponential | remote   | CPU_p95           | 155.425 |  140.705 |                      -9.471 |
| Exponential | remote   | Memory_p95        | 333.554 |  339.57  |                       1.804 |

## Edge vs Core (local vs remote, same policy/scenario)
| policy      | scenario   | metric            |   local_edge |   remote_core |   remote_vs_local_change_pct |
|:------------|:-----------|:------------------|-------------:|--------------:|-----------------------------:|
| Disable     | base       | RTT_p95           |       33     |       367     |                     1012.12  |
| Disable     | base       | Jitter_p95        |        2     |        33     |                     1550     |
| Disable     | base       | MTP_est_p95       |       31     |        68     |                      119.355 |
| Disable     | base       | PositionError_p95 |      203.19  |       379.143 |                       86.595 |
| Disable     | base       | CPU_p95           |      204.6   |       153.1   |                      -25.171 |
| Disable     | base       | Memory_p95        |      369.69  |       333.065 |                       -9.907 |
| Disable     | injected   | RTT_p95           |      134     |       433     |                      223.134 |
| Disable     | injected   | Jitter_p95        |       33     |        35     |                        6.061 |
| Disable     | injected   | MTP_est_p95       |       30     |        18     |                      -40     |
| Disable     | injected   | PositionError_p95 |       21.437 |       251.11  |                     1071.37  |
| Disable     | injected   | CPU_p95           |      205.54  |       157.7   |                      -23.275 |
| Disable     | injected   | Memory_p95        |      368.325 |       321.505 |                      -12.711 |
| Disable     | load10     | RTT_p95           |       99     |       426.01  |                      330.313 |
| Disable     | load10     | Jitter_p95        |       98     |        99.9   |                        1.939 |
| Disable     | load10     | MTP_est_p95       |       14.305 |        17.185 |                       20.133 |
| Disable     | load10     | PositionError_p95 |      368.301 |       955.974 |                      159.563 |
| Disable     | load10     | CPU_p95           |      180.735 |       128.1   |                      -29.123 |
| Disable     | load10     | Memory_p95        |      389.983 |       340.71  |                      -12.635 |
| Exponential | base       | RTT_p95           |       33     |       367     |                     1012.12  |
| Exponential | base       | Jitter_p95        |        2     |        33     |                     1550     |
| Exponential | base       | MTP_est_p95       |       19     |        39     |                      105.263 |
| Exponential | base       | PositionError_p95 |      352.679 |       381.269 |                        8.107 |
| Exponential | base       | CPU_p95           |      209.27  |       155.425 |                      -25.73  |
| Exponential | base       | Memory_p95        |      361.414 |       333.554 |                       -7.709 |
| Exponential | injected   | RTT_p95           |      139     |       365     |                      162.59  |
| Exponential | injected   | Jitter_p95        |       33     |        34     |                        3.03  |
| Exponential | injected   | MTP_est_p95       |       77     |        45     |                      -41.558 |
| Exponential | injected   | PositionError_p95 |      380.287 |       120.298 |                      -68.366 |
| Exponential | injected   | CPU_p95           |      211.84  |       157.7   |                      -25.557 |
| Exponential | injected   | Memory_p95        |      368.89  |       325.08  |                      -11.876 |
| Exponential | load10     | RTT_p95           |       98.1   |       430.9   |                      339.246 |
| Exponential | load10     | Jitter_p95        |       99.485 |        99.889 |                        0.406 |
| Exponential | load10     | MTP_est_p95       |       19.4   |        15.667 |                      -19.244 |
| Exponential | load10     | PositionError_p95 |     1084.12  |       353.116 |                      -67.429 |
| Exponential | load10     | CPU_p95           |      183.5   |       140.705 |                      -23.322 |
| Exponential | load10     | Memory_p95        |      380.59  |       339.57  |                      -10.778 |

## Load10 Server Performance Focus
| policy      | deploy   | scenario   |   CPU_mean |   CPU_p95 |   CPU_max |   Memory_mean |   Memory_p95 |   Memory_max |
|:------------|:---------|:-----------|-----------:|----------:|----------:|--------------:|-------------:|-------------:|
| Disable     | local    | load10     |    153.506 |   180.735 |     189   |       375.423 |      389.983 |       390.28 |
| Exponential | local    | load10     |    155.059 |   183.5   |     198.3 |       375.466 |      380.59  |       380.77 |
| Disable     | remote   | load10     |    117.939 |   128.1   |     134.3 |       334.494 |      340.71  |       340.84 |
| Exponential | remote   | load10     |    121.162 |   140.705 |     156.1 |       333.116 |      339.57  |       340.29 |
