# More Math

Adds math nodes for numbers and types which do not need it. Inspired by the `was_extras` node.

There is workflow folder containing examples. It will expand.

The last part of the input must be an expression. The node uses it as the output, so it can be a constant, function call, variable, or combination of these. Definitions, assignments, loops, and branches must appear before the final expression.

## Quickstart

1. Install [ComfyUI](https://docs.comfy.org/get_started).
1. Clone this repository into `ComfyUI/custom_nodes`.
1. open command prompt/terminal/bash in your comfy folder
1. activate environment `./venv/Scripts/activate`
1. go to more_math folder `cd ./custom_nodes/more_math/`
1. install requirements `pip install -r requirements.txt`
1. Restart ComfyUI.

You can also get the node from comfy manager under the name of More math.

## Features

- Functions and variables in math expressions.
- Conversion between `INT` and `FLOAT`, `INT` and `BOOLEAN`, and `AUDIO` and `IMAGE`.
  - Audio/spectrogram conversion encodes the STFT real part, log magnitude, and imaginary part into RGB; audio channels are stacked vertically. The inverse uses the real and imaginary channels and ignores log magnitude.
- Node support for `INT`, `FLOAT`, `STRING`, `CONDITIONING`, `LATENT`, `IMAGE`, `MASK`, `NOISE`, `CURVE`, `AUDIO`, `VIDEO`, `MODEL`, `CLIP`, `VAE`, `LORA`, `SIGMAS`, and `GUIDER`.
- Vector math with list literals `[v1, v2, ...]` and mixed operations between lists, scalars, and tensors.
- Custom functions `funcname(variable, variable, ...)->expression;`
  - can be used later in expressions and in other custom functions,
  - their names are function values that can be stored, passed, returned, and combined with other functions,
  - can accept and return lambda or named function values,
  - local/nested function definitions are supported,
  - shadowing built-in functions is not supported,
  - recursion is allowed, so be careful.
- Function values support pointwise arithmetic and unary math: `f + g`, `f * 2`, and `sin(f)` create new functions. Combining functions with values, lists, or tensors also gives a function, so call it before using reductions; text is the one operand a function cannot be combined with. Function operands must have matching argument counts. For example, `plus(x, y) -> x + y; times(x, y) -> x * y; (plus * times * plus)(2, 3)` returns `150`.
- Any expression that evaluates to a function can be called: `(f + g)(x)`, `fs[0](x)`, `f(1)(2)`. Calling anything else reports that it is not callable.
- Custom variables `varname=expression;`
  - can be used later in the same expression chain,
  - compound assignments are supported: `+=`, `-=`, `*=`, `/=`, `%=`.
- Assignment expressions, including prefix/postfix increment and decrement: `x = 1`, `x += 2`, `++x`, `x++`.
- Destructuring bindings: `[a, b] = [1, 2];` and `for ([a, b] in values) statement`.
- Indexed assignment `a[i, j, ...] = expression;`
  - the first write to a tensor copies it, so node inputs are never changed in place,
  - supports multidimensional tensors and nested lists,
  - scalar values and 1-element tensors/lists fill the selected slice,
  - leading singleton dimensions are squeezed when needed to match target rank.
- python-like slicing
  - `a[start:end]` or `a[start:end:step]` for 1D slices,
  - `a[start1:end1, start2:end2, ...]` for N-D slices (step can also be specified),
  - negative indices count from the end of the dimension.
- json-like dictionary literals `{key1: value1, key2: value2, ...}` for structured data. Keys can be strings or numbers or variables (variable will be evaluated to its value), values can be any expression. Indexing using [].
- Control flow:
  - `if/elif/else`
  - `while`
  - `do ... while`
  - `for`
  - blocks `{ ... }`
  - `return`
  - `break`
  - `continue`
- Stack support shared across evaluations through stack connections.
  - useful for `GuiderMath` state between steps,
  - with no stack connected, every run starts with an empty stack.
- Comments:
  - line comments `# ...`
  - block comments `/* ... */`
- When a tensor is expected, lists can often be used instead and will be promoted automatically.

### Control Flow Statements

- **Conditions** (`if`, `while`, `do ... while`, ternary) are true when the value, or any of its elements, is non-zero. On a tensor the ternary picks per element instead.
- **If/Elif/Else**: `if (condition) statement elif (condition) statement [else statement]`
- **While Loops**: `while (condition) statement`
- **Do-While Loops**: `do statement while (condition);` (runs the body at least once)
- **For Loops**: `for (variable in expression) statement` or `for ([a, b] in expression) statement`
- **Blocks**: `{ statement1; statement2; ... }`
  - New variables defined in blocks are isolated and don't leak to outer scope
  - Modifications to existing variables persist to outer scope
- **Return Statements**: `return [expression];`
  - Returns from the current function; at top level it ends the script with that value
- **For Loops**: `for (variable in expression) statement`
  - Iterates over list elements
  - Iterates over tensor elements along dimension `0`
  - Scalars are treated as one-item iterables
- **Break/Continue**: `break;`, `continue;`
  - Control loop execution (works in `while` and `for` loops)
  - Only affect loops in the same function; using them outside a loop is an error
- Scripts can be cancelled with ComfyUI's interrupt, even inside endless loops or recursion.

## Operators

- Math: `+`, `-`, `*`, `/`, `//`, `%`, `^`, `|x|` (abs / norm-style magnitude)
- Assignment: `=`, `+=`, `-=`, `*=`, `/=`, `%=`; prefix/postfix `++` and `--` are also supported.
  - also works on indexed targets, for example `a[i] += 1;` or `a[i, j] = expression;`.
- Boolean: `<`, `<=`, `>`, `>=`, `==`, `!=`
  (`false = 0.0`, `true = 1.0`)
- Ternary: `condition ? a : b`
- Numeric literals: decimal values, underscore separators (`1_000_000`), hexadecimal (`0xFF`), binary (`0b1010`), `nan`, and `inf`.
- Constants: `pi`/`PI`, `e`/`E` (case-insensitive).
- `none` / `None` / `null` / `NULL`: empty/no-value literal.
- Bitwise shifts: `<<`, `>>`
- Indexing: `x[i]` or `x[i, j, ...]`
  - works on tensors, nested lists, and strings,
  - supports scalar, tensor, and list indices.
- Lists: `[v1, v2, ...]`
  - vector math is supported,
  - lists can broadcast across tensor operations in many cases,
  - lists can be used for color triples, coordinates, kernel sizes, and permutations.
- **Length Mismatch Handling**: Math nodes that process batched values expose `length_mismatch`; the default is `error`. `do nothing` leaves input sizes unchanged, `tile` repeats shorter inputs, and `pad` fills missing entries with zeros. Model, CLIP, and VAE nodes apply it to layer counts instead, and default to `pad`: `pad` merges the union of all inputs and zero-fills layers an input lacks, `do nothing` keeps only the first model's layers, `tile` repeats an input's own layers to cover the union, and `error` fails before evaluating.

## Functions

### 1) Core Math

#### 1.1 Elementary & Numeric
- `abs(x)` or `|x|`: absolute value; tensor/list inputs are handled element-wise.
- `sqrt(x)`: square root.
- `ln(x)`: natural logarithm.
- `log(x)`: base-10 logarithm.
- `log2(x)`: base-2 logarithm.
- `exp(x)`: exponential `e^x`.
- `log1p(x)`: numerically stable `ln(1 + x)`.
- `expm1(x)`: numerically stable `exp(x) - 1`.
- `logaddexp(x, y)`: numerically stable `ln(exp(x) + exp(y))`, element-wise.
- `sinc(x)`: normalized sinc, `sin(πx)/(πx)`; returns `1` at zero.
- `cbrt(x)`: real cube root, including for negative values.
- `reciprocal(x)`: element-wise `1 / x`.
- `isnan(x)`: per-element NaN test.
- `isinf(x)`: per-element infinity test.
- `isfinite(x)`: per-element finite-value test.
- `isclose(a, b, [rtol], [atol])`: elementwise approximate comparison.
- `allclose(a, b, [rtol], [atol])`: returns `1.0` when all values are approximately equal, otherwise `0.0`.
- `pow(x, y)`: power `x^y`.
- `floor(x)`: round down.
- `ceil(x)`: round up.
- `round(x)`: round to nearest integer.
- `fract(x)`: fractional part (`x - floor(x)`).
- `sign(x)`: sign (`-1`, `0`, `1`).
- `gamma(x)`: gamma function.
- `erf(x)`: error function.
- `erfc(x)`: complementary error function, `1 - erf(x)`, evaluated directly for better tail accuracy.
- `erfinv(x)`: inverse error function.
- `clamp(x, min, max)`: clamp to interval.
- `step(x, edge)`: returns `1` when `x >= edge`, otherwise `0`.
- `dist(x1, y1, x2, y2)` / `distance`: Euclidean distance between 2D points.
- `hypot(x, y)`: element-wise Euclidean distance from the origin.

#### 1.2 Trigonometric
- `sin(x)`: sine in radians.
- `cos(x)`: cosine in radians.
- `tan(x)`: tangent in radians.
- `asin(x)`: inverse sine.
- `acos(x)`: inverse cosine.
- `atan(x)`: inverse tangent.
- `atan2(y, x)`: quadrant-aware inverse tangent.
- `degrees(x)`: convert radians to degrees.
- `radians(x)`: convert degrees to radians.

#### 1.3 Hyperbolic
- `sinh(x)`: hyperbolic sine.
- `cosh(x)`: hyperbolic cosine.
- `tanh(x)`: hyperbolic tangent.
- `asinh(x)`: inverse hyperbolic sine.
- `acosh(x)`: inverse hyperbolic cosine.
- `atanh(x)`: inverse hyperbolic tangent.

#### 1.4 Activation / ML
- `relu(x)`: `max(0, x)`.
- `silu(x)`: Sigmoid Linear Unit, equivalent to `x * sigm(x)`; applied element-wise.
- `gelu(x)`: Gaussian Error Linear Unit.
- `leaky_relu(x, [negative_slope])`: Leaky ReLU; `negative_slope` defaults to `0.01`.
- `softplus(x)`: smooth ReLU-like function.
- `softsign(x)`: bounded activation `x / (1 + abs(x))`.
- `sigm(x)`: sigmoid.
- `softmax(x, [dim])`: softmax normalization.
- `masked_softmax(logits, mask, [dim])`: softmax over nonzero mask entries; masked-out entries and fully masked slices return zero. `mask` must broadcast to `logits`; `dim` defaults to the last dimension.
- `softmin(x, [dim])`: softmin normalization.
- `group_norm(x, groups, [weight], [bias], [eps])`: PyTorch GroupNorm for channel-first tensors shaped `[N, C, ...]`; `groups` must divide `C`, affine parameters are optional vectors of length `C`, and `eps` defaults to `1e-5`.

#### 1.5 Logical
- `logical_not(x)`: element-wise logical NOT; returns `1.0` where `x` is zero and `0.0` otherwise.
- `logical_and(x, y)`: element-wise logical AND; returns `1.0` where both values are non-zero and `0.0` otherwise.
- `logical_or(x, y)`: element-wise logical OR; returns `1.0` where either value is non-zero and `0.0` otherwise.

#### 1.6 Interpolation & Remap
- `lerp(a, b, t)`: linear interpolation.
- `slerp(a, b, t, [dim])`: spherical interpolation of vector directions with linearly interpolated magnitudes. Without `dim`, all elements form one vector. Set `dim` to select an axis of vector components; all other axes identify independent vectors, and `t` may be scalar or a tensor broadcast over those axes.
- With a list `t`, `lerp`, `slerp` and the `*_ease` functions return one result per time (as does `interp` with a list `x`); list inputs from an earlier call are paired with their time, so nested curves work. Join the results into a batch with `concat(..., 0)`, e.g. `concat(slerp(slerp(V0, V1, w), slerp(V2, V3, w), w), 0)`.
- `smoothstep(x, e0, e1)`: 3rd-order smooth transition.
- `smootherstep(x, e0, e1)`: 5th-order smoother transition.
- `cubic_ease(a, b, t)` / `cubic`: cubic easing interpolation.
- `sine_ease(a, b, t)` / `sine`: sine easing interpolation.
- `elastic_ease(a, b, t)` / `elastic`: elastic easing interpolation.
- `remap(v, i_min, i_max, o_min, o_max)`: map value from one interval to another.
- `interp(x, xs, ys, [mode], [extrapolation], [closed])`: keyframe interpolation through the points `(xs, ys)`. Modes: `"linear"` (default), `"smooth"` (eases in and out of every key), `"step"` (holds a value until the next key). `extrapolation` defaults to `"clamp"`, which holds the first/last value outside the keys; `"linear"` continues the first and last segments. `closed` loops the keys instead, wrapping `x` by the period between the first and last key so the last key repeats the first. `x` can be a tensor; when `x` is a number the values can be tensors, e.g. keyframe images. Example: `interp(frame, [0, 24, 48], [0.2, 1, 0.5])`.

---

### 2) Tensor, Stats & Data Ops

#### 2.1 Element-wise / Tensor Math
- `tmin(x, y)`: element-wise minimum.
- `tmax(x, y)`: element-wise maximum.
- `tnorm(x, [dim])`: L2 normalization along the last dimension by default, or along `dim`; list input returns a nested list and tensor input returns a tensor.
- `snorm(x, [dim])`: L2/Frobenius norm of a scalar, list, or tensor. With `dim`, reduces along one or more dimensions.
- `norm(x, [p], [dims])`: p-norm globally or along one or more dimensions; `p` defaults to `2`.
- `normalize(x, [p], [dim], [eps])`: normalize each vector along `dim` (default `-1`); defaults to L2 and clamps the divisor to `eps` (`1e-12`). List input returns a nested list; tensor input returns a tensor.
- `peak_normalize(x, [target], [dims], [eps])` / `rms_normalize`: scale a tensor to a peak or RMS target globally or independently along selected dimensions. Defaults: target `1`, all dimensions together, and `eps=1e-12`. Useful for audio waveforms, image tensors, and other numeric tensors.
- `fade(x, [fade_in], [fade_out], [dim])`: applies linear fade envelopes along a dimension; fade lengths are fractions of that dimension. The default dimension is last.
- `cossim(a, b)` / `cosine_similarity`: cosine similarity.
- `flip(x, dims)`: flip selected dimensions; `dims` can be a single dimension, list, or tensor of dimensions, so multiple axes can be flipped at once.
- `swap(tensor, dim, i1, i2)`: swap two indices along dimension `dim`.

#### 2.2 Reductions & Statistical Aggregates
- `sum(x, [dims])`: sum; optional `dims` can be a single dimension or a list of dimensions.
- `mean(x, [dims])`: mean globally or along dimensions.
- `std(x, [dims])`: sample standard deviation globally or along dimensions; returns `0` when a reduction contains fewer than two values.
- `var(x, [dims])`: sample variance globally or along dimensions; returns `0` when a reduction contains fewer than two values.
- `prod(x, [dims])`: product globally or along dimensions.
- `logsumexp(x, [dims])`: numerically stable `log(sum(exp(x)))`, globally or along dimensions.
- `median(x, [dim])`: median globally or along one dimension; without `dim`, reduces all elements.
- `mode(x, [dim])`: mode globally or along one dimension; without `dim`, reduces all elements.
- `quartile(x, k, [dim])` / `quartil`: quartile (`k` in `0..4`), globally or along one dimension.
- `percentile(x, p, [dim])` / `prcnt`: percentile (`p` in `0..100`), globally or along one dimension.
- `quantile(x, q, [dim])`: quantile (`q` in `0..1`), globally or along one dimension.
- `moment(x, a, k)`: k-th moment around center `a`.
- `cov(x, y, [dims])`: sample covariance globally or along one or more dimensions; without `dims` the flattened inputs must have the same number of elements.
- `corr(x, y, [dims])` / `correlation`: Pearson correlation globally or along one or more dimensions.
- `entropy(x, [dim])`: Shannon entropy of `softmax(x)` (`x` is treated as logits); `dim` returns one entropy per slice instead of a single value.
- `any(x)`: `1.0` if any element is non-zero.
- `all(x)`: `1.0` if all elements are non-zero.
- `count(x)` / `length(x)` / `cnt(x)`: number of elements or length.
- `cummax(x, [dim])`: cumulative maximum; `dim` defaults to `0`.
- `cummin(x, [dim])`: cumulative minimum; `dim` defaults to `0`.
- `cumsum(x, [dim])`: cumulative sum; `dim` defaults to `0`.
- `cumprod(x, [dim])`: cumulative product; `dim` defaults to `0`.
- `smin(x, ...[, dims])`: scalar minimum across inputs; optionally reduce the first tensor/list input across `dims`.
- `smax(x, ...[, dims])`: scalar maximum across inputs; optionally reduce the first tensor/list input across `dims`.
- `weighted_mean(x, weights, [dims])`: computes `sum(x * weights) / sum(weights)` globally or along one or more dimensions; raises an error if a reduction's weights sum to zero.
- `masked_sum(x, mask, [dims])` / `masked_mean`: reduce only entries where `mask` is nonzero; the mask broadcasts to `x`, and empty selections return zero.
- `masked_std(x, mask, [dims])`: sample standard deviation over selected entries; empty and singleton selections return zero.
- `masked_min(x, mask, [dims])` / `masked_max`: minimum or maximum of selected entries; empty selections return zero.
- `masked_normalize(x, mask, [p], [dim], [eps])`: normalize selected values along `dim` (default `-1`); unselected values are zero.
- `window(x, size, [step], [dim])`: extract sliding windows along `dim` (default `-1`); `step` defaults to `size`. The window axis is appended to the result.
- `moving_sum(x, size, [step], [dim])`, `moving_mean`, `moving_median`, `moving_std`, `moving_min`, `moving_max`: reduce each sliding window along its appended window axis. `moving_std` uses sample standard deviation and returns zero for size-one windows.

#### 2.3 Sorting / Selection / Indices
- `sort(x, [descending], [dim])`: tensors are sorted along the specified dimension (`dim`); if `dim` is not specified, it defaults to the last dimension (`dim=-1`); lists use Python sorting.
- `argsort(x, [descending], [dim])`: returns indices along `dim` (defaults to last dimension); `descending` defaults to `false`.
- `argmin(x, [as_position], [dim])`: global minimum index, or indices along `dim`; `as_position` returns global coordinates and cannot be combined with `dim`.
- `argmax(x, [as_position], [dim])`: global maximum index, or indices along `dim`; `as_position` returns global coordinates and cannot be combined with `dim`.
- `topk(x, k, [dim])`: tensors keep the same shape and all non-top-k values are zeroed; defaults to the last dimension. Lists return the sorted top-k slice.
- `botk(x, k, [dim])`: same as `topk`, but for smallest values.
- `topk_ind(x, k, [dim])` / `topk_indices`: top-k indices along `dim`; without `dim`, uses global indices from `flatten()`.
- `botk_ind(x, k, [dim])` / `botk_indices`: bottom-k indices along `dim`; without `dim`, uses global indices from `flatten()`.
- `unique(x, [dim])`: sorted unique values for tensors and lists; with `dim`, the sorted unique slices along that dimension.
- `where(cond, a, b)`: tensor broadcasting for tensor inputs; recursive truthy selection for lists/scalars.
- `histogram(x, bins, [min], [max])` / `hist`: histogram counts from `flatten()` in the given interval; omitted `min`/`max` use the smallest and largest value
- `gather(tensor, dim, indices)`: gather values along `dim` using `indices`
- `scatter(tensor, dim, indices, src)`: scatter values from `src` along `dim` using `indices`
- `scatter_add(tensor, dim, indices, src)`: scatter-add values from `src` along `dim` using `indices`
- `nonzero(x)`: returns coordinate indices for non-zero elements.
- `one_hot(indices, classes)`: converts integer class indices into float32 one-hot vectors; indices must be in `0..classes-1`.

#### 2.4 Shape / Structure / Layout
- `shape(x)`: returns shape as a Python list.
- `flatten(x, [dim])`: flattens tensor or nested list; `dim` flattens from that dimension on and needs a tensor.
- `reshape(tensor, shape)` / `rshp`: reshape with element-count validation.
- `squeeze(x, [dim])`: removes singleton dimensions; optional `dim` follows PyTorch semantics.
- `unsqueeze(x, dim)`: inserts a singleton dimension at `dim`.
- `transpose(x, dim0, dim1)` / `swapaxes`: swaps two dimensions.
- `permute(tensor, dims)` / `perm`: reorder dimensions.
- `crop(tensor, position, size)`: extract a region from tensor or string.
- `pad(tensor, padding, [mode], [value])`: pad tensor. `mode` is `constant` (default), `replicate`, `reflect` or `circular`; `value` fills constant padding.
- `overlay(base, overlay, offset, [opacity], [mode])`: overlay one value/tensor onto another. For tensors, `mode` applies a blend mode from `blend()` to the pasted region.
- `append(a, b)`: append or concatenate items, lists, and tensors.
- `repeat(x, count, [dims])`: repeat values; tensor `count` can be a scalar or a per-dimension list when `dims` is provided.
- `batch_shuffle(tensor, indices)` / `shuffle` / `select`: reorder along batch dimension.
- `concatenate(..., dim)` / `concat` / `cat`: concatenate tensors or lists; a single list of tensors, `concat(list, dim)`, concatenates its elements.
- `stack(tensors, [dim])` / `stack(x, ..., dim)`: stack a non-empty list of tensors, or separate tensors followed by `dim`, along a new dimension.
- `roll(tensor, shifts, [dim])`: circular shift.
- `tensor(shape, [value, [type]])`: create a filled tensor; `type` a tensor to copy its dtype to self when being created.
- `zeros(shape, [dtype_template])` / `ones(shape, [dtype_template])`: create zero- or one-filled tensors; an optional tensor supplies the output dtype.
- `eye(n, [dtype_template])`: create an `n`-by-`n` identity matrix; an optional tensor supplies the output dtype.
- `interpolate_linear(tensor, scale)`: linear interpolation-based resizing. Scale can be a single float or a list. When it is a list, it is interpreted as the target output size.
- `interpolate_area(tensor, scale)`: area interpolation-based resizing.
- `interpolate_nearest(tensor, scale)` / `interpolate_nearest_exact`: nearest neighbor interpolation-based resizing.
- `resample(x, count, [dim], [mode])`: resize one tensor dimension to `count` samples using `"linear"` (default) or `"nearest"` interpolation.
- `align(a, b, [dim], [mode])`: resample `b` so its selected dimension matches `a`; interpolation modes match `resample`.

#### 2.5 Linear Algebra
- `dot(a, b)`: dot product after flattening.
- `outer(a, b)`: outer product of flattened inputs.
- `matmul(a, b)`: matrix multiplication.
- `cross(a, b)`: cross product; last dimension must be `3`.
- `trace(x)`: sum of the main diagonal of each square matrix.
- `det(x)`: determinant of each square matrix. Singular square matrices return `0`; non-square inputs or inputs with fewer than two dimensions raise an error because their determinant is undefined.
- `solve(A, b)`: solve the square linear system `A*x = b`; prefer this to computing `inv(A) @ b`.
- `matrix_rank(x, [tol])`: numerical rank of each matrix; optional `tol` is the absolute singular-value tolerance.
- `inv(x, [pseudo])`: matrix inverse; `pseudo` defaults to false. A singular or non-square matrix raises an error in ordinary mode. Set `pseudo` to a truthy value (for example, `1`) to compute the Moore–Penrose pseudoinverse, which also supports singular and rectangular matrices.
- `pinv(x)`: inverse permutation (`result[x[i]] = i`); this is not the matrix pseudoinverse, use `inv(x, 1)` for that.
- `singular_value_decomposition(x,[full_matrices])`/`svd`: singular value decomposition.
- `diagonal_matrix(x,shape,[offset],[dim1],[dim2])` / `diag`: create a diagonal matrix from a vector. The diagonal can be offset from the main diagonal using the `offset` parameter. The `dim1` and `dim2` parameters specify which dimensions to use for the diagonal.

#### 2.6 Mapping / Sampling
- `map(tensor, c1, ...)`: coordinate remapping via `grid_sample`.
  - supports up to `3` coordinate inputs,
  - uses sampling coordinates derived from the provided coordinate tensors or functions,
  - intended for spatial remapping / resampling.
- `get_value(tensor, position)`: read value at an N-D position using flat offset math. Superseded by tensor[position] indexing.

#### 2.7 Losses / Image Metrics
- `mse(a, b, [reduction])`: mean squared error; reduction is `mean` (default), `sum`, or `none` (`none` returns element-wise values).
- `mae(a, b, [reduction])`: mean absolute error; reduction is `mean` (default), `sum`, or `none` (`none` returns element-wise values).
- `huber_loss(prediction, target, [delta], [reduction])`: Huber regression loss; `delta` defaults to `1` and reduction defaults to `mean` (`sum` and `none` are also supported).
- `cross_entropy(logits, target, [dim], [reduction])`: classification cross-entropy; `target` may contain class indices or probabilities matching `logits`. Class dimension defaults to `1` for multi-dimensional logits and `0` for a class vector; reduction defaults to `mean`.
- `psnr(a, b, [data_range])`: peak signal-to-noise ratio in decibels; `data_range` defaults to `1` and must be positive.

---

### 3) Imaging & Spatial Processing

#### 3.1 Filters & Convolution
- `blur(x, sigma, [auto_channels])` / `gaussian`: Gaussian blur using separable convolution. If `auto_channels` is truthy, tries orienting the input such that channel is in the direction of the filter; otherwise it expects the color dimension to be last.
- `gaussian_filter(x, sigma, [dims])` / `lowpass`: separable Gaussian filtering on a tensor of any rank; defaults to the last dimension, and `dims` may select several dimensions.
- `highpass(x, sigma, [dims])`: subtracts the Gaussian low-pass result from the input.
- `unsharp_mask(x, amount, [sigma], [dims])` / `unsharp`: adds a scaled high-pass residual; works on images, audio, and other real tensors.
- `local_contrast(x, amount, [sigma], [dims], [eps])`: boosts deviations from the local Gaussian mean using local standard deviation.
- `edge(x, [kernel_size])`: Sobel-style edge detection.
- `ezconvolution(tensor, ...)` / `ezconv`: convolution with auto layout handling.
- `convolution(tensor, ...)` / `conv`: direct convolution. Expects [batch, channel, spatial...] layout.

#### 3.2 Mask Morphology
- `dilate(x, [kernel_size], [iterations])`: dilation, repeated `iterations` times (default 1).
- `erode(x, [kernel_size], [iterations])`: erosion, repeated `iterations` times (default 1).
- `morph_open(x, [kernel_size], [iterations])`: opening = erosion followed by dilation, repeated `iterations` times (default 1).
- `morph_close(x, [kernel_size], [iterations])`: closing = dilation followed by erosion, repeated `iterations` times (default 1).
- `distance_transform(mask, [threshold], [sampling])`: exact Euclidean distance in pixels from each pixel inside the mask (above `threshold`, default `0.5`) to the nearest pixel outside it; outside pixels are `0`. Use `distance_transform(1 - mask)` for the distance outside the mask, e.g. for feathering. `sampling` is the pixel spacing per dimension, a number or a list (default 1).

#### 3.3 Blending
- `blend(base, top, mode, [opacity])`: blends `top` onto `base` like layers in an image editor; shapes broadcast. Modes: `normal`, `multiply`, `screen`, `overlay`, `soft_light`, `hard_light`, `darken`, `lighten`, `difference`, `exclusion`, `add`, `subtract`, `color_dodge`, `color_burn`. Use `overlay(..., mode)` to place a smaller layer at an offset.

---

### 4) Optical Flow
- `rife(img1, img2, [tiling_size, iterations, multi_scale])`: compute optical flow using a RAFT-based model.
  - uses the first checkpoint in `models/optical_flow`; if there is none, torchvision's RAFT-large weights are downloaded once and saved there.
  - `tiling_size` chunks the image into overlapping `tiling_size`x`tiling_size` tiles to conserve memory; defaults to `0` (auto-enables `1024`x`1024` tiling above 2MPx); a value between `0` and `1` is taken as a fraction of the resolution instead.
  - `iterations` defaults to `12`.
  - `multi_scale` (default `false`) also runs a low-resolution pass of the base image to help catch large movements.
- `motion_mask(flow)`: motion/occlusion mask from flow.
- `flow_to_image(flow)`: visualize flow as RGB.
- `flow_apply(image, flow)`: warp image by flow.
- `resize_flow(flow, size)` / `flow_resize`: resize `[..., H, W, 2]` flow to `[height, width]` and scale displacements to the new pixel grid.
- `flow_mag(flow)` / `flow_magnitude`: flow vector magnitude (or anything else, uses first 2 positions of last dimension).
- `flow_ang(flow)` / `flow_angle`: flow vector angle in radians (`atan2(dy, dx)`).  (or anything else, uses first 2 positions of last dimension)

---

### 5) Frequency Domain (FFT)
- `fft(x, [dims], [norm])`: fast Fourier transform across all dimensions by default; `dims` may be one dimension or a list. `norm` is `backward` (default), `forward` or `ortho`.
- `ifft(x, [shape], [dims], [norm])`: inverse FFT; `shape` still sets frequency variables only, `dims` selects transform dimensions, and `norm` is `backward` (default), `forward` or `ortho`.
- `stft(x, n_fft, [hop_length], [win_length], [window], [center], [normalized])`: centered, one-sided complex short-time Fourier transform along the last axis. Defaults: hop `n_fft // 4`, window length `n_fft`, Hann window, `center=true`, and `normalized=false`. Window may be `hann`, `hamming`, `blackman`, `bartlett`, `rectangular`, or a 1D tensor.
- `istft(x, n_fft, [hop_length], [win_length], [window], [length], [center], [normalized])`: reconstructs a real signal from `stft`; use the same FFT, hop, window length, window, center, and normalization settings. Optional `length` sets the reconstructed signal length.
- `rfft(x, [dim], [norm])`: real-input FFT along `dim` (defaults to the last dimension); `norm` is `backward` (default), `forward`, or `ortho`.
- `irfft(x, [n], [dim], [norm])`: inverse real FFT; `n` and `dim` are optional, and `norm` is `backward` (default), `forward`, or `ortho`.
- `angle(x)`: phase angle of complex values.
- `complex(real, imag)`: constructs complex values from real and imaginary components; inputs broadcast.
- `polar(magnitude, phase)`: constructs complex values from magnitudes and phases in radians.
- `real(x)`, `imag(x)`, `conj(x)` / `conjugate(x)`: access components or take the complex conjugate. `imag` of real input returns zero.

---

### 6) Random & Noise

#### 6.1 Random Distributions
- Random distributions use the supplied seed for repeatable samples on the same device and PyTorch backend.
- Scalar parameters use the node input shape by default; pass a trailing `shape` list to request another output shape.
- Exponential, Cauchy, log-normal, Gamma, Beta, Laplace, Gumbel, Weibull, chi-squared, and Student’s t accept tensor or list distribution parameters and apply them elementwise. Non-scalar parameters infer their broadcast shape; a 0-D or single-element tensor remains scalar. With an explicit `shape`, parameters must broadcast to that shape.
- Bernoulli accepts a tensor of per-element probabilities and Poisson accepts a tensor of per-element rates; each tensor determines the output shape. Their optional `shape` is used for scalar parameters.
- The `rand<dist>(...)` and `random_<distribution>(...)` aliases use the same function; see the entries for parameter names and behavior.
- `noise(seed, [shape])` / `randn` / `random_normal`: standard normal noise; same seeded generator as the `Random Noise` node.
- `rand(seed, [shape])` / `randu` / `random_uniform`: uniform samples in `[0, 1)`.
- `rande(seed, rate, [shape])` / `random_exponential`: exponential distribution with mean `1 / rate`; tensor/list rates apply elementwise.
- `randc(seed, median, sigma, [shape])` / `random_cauchy`: Cauchy distribution; tensor/list parameters apply elementwise.
- `randln(seed, mean, std, [shape])` / `random_log_normal`: log-normal distribution; `mean` and `std` describe the underlying normal distribution and may be tensors/lists.
- `randb(seed, probability, [shape])` / `random_bernoulli`: Bernoulli distribution; tensor probabilities set the output shape.
- `randbin(seed, n, p, [shape])` / `random_binomial`: binomial distribution.
- `randp(seed, rate, [shape])` / `random_poisson`: Poisson distribution; tensor rates set the output shape.
- `randg(seed, concentration, scale, [shape])` / `random_gamma`: Gamma distribution; tensor/list parameters apply elementwise.
- `randbeta(seed, alpha, beta, [shape])` / `random_beta`: Beta distribution; tensor/list parameters apply elementwise.
- `randl(seed, loc, scale, [shape])` / `random_laplace`: Laplace distribution; tensor/list parameters apply elementwise.
- `randgumbel(seed, loc, scale, [shape])` / `random_gumbel`: Gumbel distribution; tensor/list parameters apply elementwise.
- `randw(seed, scale, concentration, [shape])` / `random_weibull`: Weibull distribution; tensor/list parameters apply elementwise.
- `randchi2(seed, df, [shape])` / `random_chi2`: chi-squared distribution; tensor/list `df` applies elementwise.
- `randt(seed, df, [shape])` / `random_studentt`: Student’s t distribution; tensor/list `df` applies elementwise.
- `pink_noise(seed, [shape], [dim])` / `pink`: seeded pink noise with an approximately `1/f` power spectrum along `dim` (default: `-1`).
- `brown_noise(seed, [shape], [dim])` / `brown`: seeded brown noise with an approximately `1/f^2` power spectrum along `dim` (default: `-1`).
- Pink and brown noise are normalized to zero mean and unit variance independently along the selected dimension; a dimension shorter than two values falls back to seeded white noise. `dim` accepts negative indices.

#### 6.2 Procedural Noise
All procedural noises return values in `0..1`. Their scales, jitter, warp strength, and octave counts are scalar controls, not per-element parameter tensors. `offset` may be a scalar or a list/tensor of coordinate offsets, one per grid dimension; it shifts the sampling grid rather than scaling individual noise values.
- `perlin(seed, scale, [octaves, [offset, [shape, [persistence, [lacunarity]]]]])` / `perlin_noise`: smooth gradient noise on arbitrary-dimensional grids; `scale` is scalar and `offset` is per dimension. `persistence` defaults to `0.5` and `lacunarity` to `2`.
- `voronoi(seed, scale, [jitter], [offset], [shape])` / `cellular` / `worley` / `voronoi_noise` / `cellular_noise`: cellular/Voronoi noise; `scale` and `jitter` are scalar, and `jitter` is clamped to `0..1`.
- `plasma(seed, scale, [octaves, [offset, [shape, [persistence, [lacunarity]]]]])` / `turbulence` / `plasma_noise`: high-frequency turbulence-style noise; persistence defaults to `0.5` and lacunarity to `2`.
- `ridged(seed, scale, [octaves, [offset, [shape, [persistence, [lacunarity, [ridge_power]]]]]])` / `ridged_noise`: ridged multifractal noise with sharp peaks; persistence defaults to `0.5`, lacunarity to `2`, and ridge power to `2`.
- `domain_warp(seed, scale, warp_scale, warp_strength, [octaves, [warp_octaves, [offset, [shape, [persistence, [lacunarity]]]]]])` / `domain_warp_noise`: domain-warped noise; persistence defaults to `0.5` and lacunarity to `2` for both base and warp fields.

#### 6.3 Noise Schedules
Same schedules as ComfyUI's scheduler nodes, as a tensor of sigmas for the `SIGMAS` node.
- `sigm_karras(steps, sigma_min, sigma_max, [rho])`: Karras schedule, `rho` defaults to `7`; ends with a final `0`.
- `sigm_exponential(steps, sigma_min, sigma_max)`: evenly spaced in log sigma; ends with a final `0`.
- `sigm_polyexponential(steps, sigma_min, sigma_max, [rho])`: polynomial in log sigma, `rho` defaults to `1`; ends with a final `0`.
- `sigm_laplace(steps, sigma_min, sigma_max, [mu], [beta])`: Laplace schedule, `mu` defaults to `0` and `beta` to `0.5`; like ComfyUI's Laplace scheduler it has no final `0`.

---

### 7) Bitwise

#### 7.1 Shift Operators
 - `a << b`: Bitwise left shift.
 - `a >> b`: Bitwise right shift.

 #### 7.2 Bitwise Functions
- `band(a, b)` / `bitwise_and`: bitwise AND.
- `bor(a, b)` / `bitwise_or`: bitwise OR.
- `bxor(a, b)` / `bitwise_xor`: bitwise XOR.
- `bnot(a)` / `bitwise_not`: bitwise NOT.
- `bitcount(a)` / `popcount` / `popcnt`: number of set bits.

---

### 8) Strings
- `upper(str)`: convert to uppercase.
- `lower(str)`: convert to lowercase.
- `trim(str)`: trim surrounding whitespace.
- `split(str, [delimiter])`: split string.
- `join(list, [separator])`: join list into string.
- `substring(str, start, [length])` / `substr`: substring extraction.
- `find(str, search)`: first match position.
- `replace(str, search, replacement)`: replace occurrences.
- `startswith(str, prefix)`: returns `1.0` if the string starts with `prefix`, otherwise `0.0`.
- `endswith(str, suffix)`: returns `1.0` if the string ends with `suffix`, otherwise `0.0`.
- `regex_search(str, pattern)`: position of the first match of the regular expression `pattern`, or `-1`.
- `regex_replace(str, pattern, replacement)`: replace every regular-expression match; `replacement` can refer to groups as `\1`.
- `to_json(value)` / `json_encode(value)`: encode dictionaries, lists, and tensors as JSON. Tensors become nested arrays.
- `from_json(text)` / `json_decode(text)`: decode JSON objects to dictionaries and arrays to lists. Tensor dtype and device are not preserved.
- `format(value, [spec])`: format numbers as text; `spec` is a number of decimals (`format(x, 2)`) or a Python format spec (`format(x, ".3e")`). Defaults to the shortest form, so `0.3` stays `"0.3"`. Lists and tensors are formatted per element.

---

### 9) Color
- `rgb_to_hsv(...)`: convert RGB to HSV.
- `hue_rotate(rgb, degrees, [channel_dim])`: rotate hue in OKLab for RGB or RGBA tensors; defaults to channels in the last dimension and preserves alpha.
- `saturate(rgb, factor, [channel_dim])`: scale OKLab chroma for RGB or RGBA tensors; `1` preserves chroma and `0` removes it.
  - accepts packed tensor/list input or separate `r, g, b`,
  - optional trailing boolean argument enables hue in degrees - the 2nd argument in packed mode (`rgb, [degrees]`), the 4th in separate mode (`r, g, b, [degrees]`).
- `hsv_to_rgb(...)`: convert HSV to RGB.
  - accepts packed tensor/list input or separate `h, s, v`,
  - optional trailing boolean argument treats hue as degrees - the 2nd argument in packed mode (`hsv, [degrees]`), the 4th in separate mode (`h, s, v, [degrees]`).
- `rgb_to_oklab(...)`: convert RGB to OKLab.
   - accepts packed tensor/list input or separate `r, g, b`.
- `oklab_to_rgb(...)`: convert OKLab to RGB.
   - accepts packed tensor/list input or separate `L, a, b`.
-  `rgb_to_cielab(...)`: convert RGB to CIELAB.
   - accepts packed tensor/list input or separate `r, g, b`.
-  `cielab_to_rgb(...)`: convert CIELAB to RGB.
   - accepts packed tensor/list input or separate `L, a, b`.
- `luminance(rgb)` / `luminance(r, g, b)`: Rec.709 luminance `0.2126 R + 0.7152 G + 0.0722 B`; the color dimension is removed.
- `grayscale(image)`: replaces R, G, B with their luminance, keeping the shape and any alpha channel.
- `int_to_rgb(value)`: convert packed integer color to RGB triplet.
- `rgb_to_int(...)`: convert RGB triplet to packed integer color.

---

### 10) Utility & Conversion
- `print(x)`: print value and return it.
- `print_shape(x)` / `pshp`: print shape and return value.
- `range(start, end, step)`: numeric sequence as a list.
- `linspace(start, end, count, [endpoint])`: evenly spaced sequence; falsy `endpoint` stops before `end`.
- `logspace(start, end, count, [base])`: logarithmically spaced sequence; `base` defaults to 10.
- `nan_to_num(x, nan, posinf, neginf)` / `nvl`: replace `NaN` and infinities.
- `timestamp()` / `now`: current Unix timestamp.
- `int(x)`: convert to int32 or nested int values.
- `float(x)`: convert to float or nested float values.
- `as_nested(x)` / `as_nested_tensor`: convert a list to a nested tensor, useful for video/audio models. Values can have different, incompatible shapes.

___

### 11) Generators
- `text_image(text, font, size, [max_width], [weight], [rotation_angle], [line_spacing], [italic], [underline])` - renders text to a 2D tensor with values in `0..1`.
  - `font` is an installed font name or a font file in a system font folder or the ComfyUI input folder; installed fonts are scanned once, so restart ComfyUI after installing new ones,
  - if the requested weight or italic face is missing, bold and italic are synthesized from the regular face.
- `gradient(shape, start, end, [generator], [curve], [rotation])` - maps the sampled coordinates into a normalized space where `start` is `(0, ..., 0)` and `end` is `(1, 0, ..., 0)`, then applies rotation. The result is a field with shape `shape` when a generator returns scalar values.
  - `start` and `end` are coordinate lists with one value per shape dimension.
  - `curve` receives the full scalar normalized sample field and returns values passed to `generator`. `generator` is called once with the curve output, or with the scalar normalized field when `curve` is omitted, and returns one value per sample. They run in curve-then-generator order; omitted lambdas pass their input through.
  - `rotation` is an optional list of plane-rotation angles in radians, applied after normalization. A list no longer than the roll-plane count rotates only axes after the first; longer lists rotate all coordinate planes in `(0,1), (0,2), ...` order. Missing angles are zero.
- `curve(count, start, end, [curve_lambda], [rotation], [closed])` - uses the same normalized and rotated coordinate space as `gradient`, then returns sampled points as a float tensor shaped `[point_count, point_dimension]`. Truthy `closed` repeats the first point as the last one.
  - `start` and `end` are spatial coordinate lists with one value per sample-space dimension. `curve_lambda` receives each scalar normalized position and returns a new point; when omitted, the scalar becomes a one-coordinate point. Rotation follows the same plane order as `gradient`.
- `halton(count, [shape])` - returns deterministic low-discrepancy points in `[0, 1)` as a float tensor shaped `[count, point_dimension]`. Each coordinate dimension uses the next prime base; `shape` is an optional shape list whose rank determines `point_dimension`, defaulting to the rank of the node's input shape.
- `grid_points(shape)` - returns every row-major grid coordinate as a float tensor shaped `[product(shape), rank(shape)]`.
- `transform_points(points, matrix)` - applies an affine homogeneous matrix to points shaped `[point_count, point_dimension]`. Uses column-vector matrix convention; translation is in the matrix's last column. A 2D matrix has rows `[v1, v2, tx]`, `[v3, v4, ty]`, `[0, 0, 1]`.
- `rasterize_points(points, shape, [values], [mode])` - rounds grid-index coordinates to nearest cells and combines values into a float field shaped like `shape`. Values default to one per point; out-of-bounds points are ignored. `mode` combines points that land on the same cell: `"sum"` (default), `"max"` or `"min"`; empty cells stay 0.
- `curve_distance(points, shape, [smooth], [max_samples])` - returns the Euclidean distance from each grid cell to the nearest point on an ordered polyline. Vertices use grid-index coordinates. `smooth` defaults to 0 for the straight polyline; 1 follows a centripetal Catmull-Rom spline through the vertices, with intermediate values blending between the two. Smoothing samples the spline about once per grid cell; `max_samples` caps the total sample count, and values below 1 keep the default.
- `curve_vector(points, shape, [smooth], [max_samples])` - returns vectors from each grid cell toward its nearest point on an ordered polyline, shaped `[*shape, rank(shape)]`. Vector magnitude equals `curve_distance`; vertices use grid-index coordinates and `smooth` and `max_samples` behave as in `curve_distance`.
- `curve_tangent(points, shape, [smooth], [max_samples])` - returns the unit direction along the polyline at each grid cell's nearest point, shaped `[*shape, rank(shape)]`. Cells whose curve has no direction get a zero vector. `smooth` and `max_samples` behave as in `curve_distance`.
- `curve_parameter(points, shape, [smooth], [max_samples])` - returns where each grid cell's nearest curve point sits along the curve as a float field shaped `[*shape]`, from 0 at the first vertex to 1 at the last. `smooth` and `max_samples` behave as in `curve_distance`.
- `curve_normal(points, shape, [smooth], [max_samples])` - returns the unit vector perpendicular to the curve at each grid cell's nearest point, shaped `[*shape, 2]`: the `curve_tangent` turned a quarter turn counterclockwise. `shape` must be rank 2 and `smooth` and `max_samples` behave as in `curve_distance`.
- `curve_nearest(points, query, [smooth], [max_samples])` - returns the nearest point on the polyline for each row of `query` shaped `[query_count, point_dimension]`. The distance to the curve is `norm(result - query)` and `smooth` and `max_samples` behave as in `curve_distance`.
- `curve_length(points, [smooth], [max_samples])` - returns the arc length of an ordered polyline in grid-index units as a scalar. `smooth` and `max_samples` behave as in `curve_distance`.
- `polygon_distance(points, shape, [smooth], [max_samples])` - signed distance from each grid cell to a closed polyline, negative inside and positive outside. Vertices use grid-index coordinates, the path closes from the last vertex back to the first, and `shape` must be rank 2 to measure inside and outside. `smooth` rounds the closed path.
- On CUDA, these functions size query batches from currently free VRAM, reserving half for other allocations; they process all segments together within each batch.
- `resample_curve(points, count, [smooth], [max_samples], [closed])` - resamples an ordered point path to `count` evenly spaced arc-length samples. `smooth` defaults to 0 for linear interpolation; 1 uses centripetal Catmull-Rom smoothing, with intermediate values blending between the two. `max_samples` caps the spline samples used for smoothing; values below 1 use enough samples to resolve `count`. `closed` treats the path as cyclic so smoothing wraps through the closing segment instead of kinking at the ends.
- `bezier(points, t)` - evaluates a Bézier curve from control points shaped `[control_point_count, point_dimension]`; `t` can be a scalar, list, or tensor, and the result shape is `[*t.shape, point_dimension]`. Values outside `0..1` extrapolate.
- `catmull_rom(points, t, [closed])` - evaluates the same centripetal Catmull-Rom spline that `resample_curve` smooths with, at `t` values where `0` gives the first point and `1` gives the last; values outside `0..1` extrapolate, or wrap through the closing segment when `closed` is truthy. `t` can be a scalar, list, or tensor, and the result shape is `[*t.shape, point_dimension]`.
- `coordinates(shape, dim, [dtype])` / `coords` - axis-aligned gradient yielding the index coordinate along `dim`. The optional dtype template supplies the output dtype; defaults to float32.


---

### 12) State / Stack
- `stack_push(id, value)`: push into stack slot.
- `stack_pop(id)`: pop from stack slot.
- `stack_get(id)`: read top value without removing it.
- `stack_clear(id)`: clear stack slot.
- `stack_has(id)`: check whether slot exists and is non-empty.

### 13) Dictionary
 - `add_key(dict, key, value)` - add a key-value pair to a dictionary.
 - `remove_key(dict, key)` / `rm_key` - remove a key-value pair from a dictionary.
 - `keys(dict)` - returns a list of dictionary keys in insertion order.
 - `get_changed_keys(dict)` / `changed_keys` - keys modified or added since the baseline.
 - `get_added_keys(dict)` / `added_keys` - keys added since the baseline.
 - `get_removed_keys(dict)` / `removed_keys` - keys removed since the baseline.
 - `get_unchanged_keys(dict)` / `unchanged_keys` - keys unchanged since the baseline.
 - `enable_tracking(dict)` / `track_on` - enable change tracking and return the dict.
 - `disable_tracking(dict)` / `track_off` - disable change tracking and return the dict.
 - `reset_tracking(dict)` / `track_reset` - reset the tracking state and return the dict.

## Variables

 - **Common variables (except FLOAT)**:
   - `D{N}` - position in n-th dimension of tensor, for example `D0`, `D1`, `D2`
   - `S{N}` - size of n-th dimension of tensor, for example `S0`, `S1`, `S2`
   - `V{N}` - value input, for example `V0`, `V1`, `V2`
   - `V` - list of value inputs
   - `F{N}` - float input, for example `F0`, `F1`, `F2`
   - `F` - list of float inputs
   - `Fcnt` or `F_count`: number of float inputs
   - `Vcnt` or `V_count`: number of value inputs
   - `depth`: Current recursion depth (0 at top level)
 - **Fields on structured inputs** (LATENT, CONDITIONING, AUDIO, VIDEO, MODEL, VAE, CLIP, LORA, NOISE, GUIDER, CURVE):
   - For each connected input `V{N}`, string-keyed fields whose names match `[A-Za-z_][A-Za-z0-9_]*` are available as `V{N}_{field}`. Names are case-sensitive; a missing field is an undefined variable.
   - Fields are scoped to their input: `V0_scale` reads only `V0`, even if `V1` also has a `scale` field.
   - `V{N}_metadata` is the whole input mapping. For VIDEO, this is the component mapping; the video's nested metadata is `V{N}_metadata["metadata"]`.
   - Use bracket indexing for nested values or keys that are not valid field names, for example `V0_metadata["settings"]["gain"]`. `keys()` also works, e.g. `length(keys(V0_metadata))`.
   - Other input types (`IMAGE`, `MASK`, `SIGMAS`, `FLOAT`, `STRING`) do not expose mapping fields or `V{N}_metadata`.
 - **common inputs** (legacy):
   - `a`, `b`, `c`, `d`
 - **Extra floats** (legacy):
   - `w`, `x`, `y`, `z`
 - **INSIDE IFFT**
   - `F` or `frequency_count` – frequency count (freq domain, iFFT only)
   - `K` or `frequency` - isotropic frequency (Euclidean norm of indices, iFFT only)
   - `Kx`, `Ky`, `K_dimN` - frequency index for specific dimension
   - `Fx`, `Fy`, `F_dimN` - frequency count for specific dimension
 - **IMAGE and LATENT**:
   - `C` or `channel` - channel of image
   - `X` - X position in image, origin in top-left
   - `Y` - Y position in image, origin in top-left
   - `W` or `width` - image width
   - `H` or `height` - image height
   - `B` or `batch` - batch index
   - `T` or `batch_count` - number of batches
   - `N` or `channel_count` - channel count
 - **LATENT**
   - `V{N}` and `V{N}_samples` refer to that input's sample tensor (`samples` is always present in ComfyUI latents).
   - Other latent-dictionary fields are available by name when present, such as `V{N}_noise_mask` and `V{N}_batch_index`; `V{N}_metadata` gives the full dictionary.
   - The expression result replaces `samples` in the output latent. Other latent fields come from the first connected input.
   - `V{N}_{M}` refers to component `M` of a nested tensor input; for example, `V0_1` is its second component.
 - **CONDITIONING**
   - `V{N}` is the conditioning tensor in the main expression and keeps its existing meaning (pooled output) in the pooled-output expression.
   - `V{N}_tensor` names the conditioning tensor in either expression. `V{N}_pooled_output` is available in either expression only when that input has a non-`None` pooled output.
   - `V{N}_metadata` is the metadata dictionary from the input's first conditioning segment. Its fields, such as `attention_mask`, are also available as `V{N}_{field}`.
   - If no input has a pooled output, the pooled-output expression is skipped and the result's `pooled_output` is zero.
 - **MODEL, VAE, CLIP**:
   - `V{N}_d` - difference against the original input (for example applied lora)
   - `K` or `key` - name of current layer. For example, `proj_out.bias`, `diffusion_model.blocks.5.attn.out_proj.weight` or `txtfusion.layerwise_blocks.0.prenorm.scale`.
   - `L` or `layer` - index of current layer
   - `LC` or `layer_count` - number of layers
   - Patcher dictionaries exposed on each input `V{N}` (in both autogrow and dict mode), and collected in `V{N}_metadata`:
     - Always present on ComfyUI `ModelPatcher`: `V{N}_model_options`, `V{N}_patches`, `V{N}_object_patches`, `V{N}_weight_wrapper_patches`, `V{N}_attachments`.
 - **LORA**:
   - Same `K`/`key`, `L`/`layer`, `LC`/`layer_count` variables as MODEL/VAE/CLIP in autogrow mode (no `V{N}_d`, since LoRA tensors are already deltas).
   - `V{N}_metadata` exposes the raw LoRA dictionary in both autogrow mode and dict mode (for example reading a sibling key via `V0_metadata["...alpha"]` or inspecting `keys(V0_metadata)`). Valid identifier keys are also available as `V{N}_{field}`.
 - **IMAGE KERNEL**: in `conv`/`convolution` or `ezconv`/`ezconvolution` function kernel input
   - `kX`, `kY`, `kZ` (also lowercase `kx`, `ky`, `kz`) - position in kernel, centered at `0.0`; `kZ`/`kz` is only set for 3D kernels
   - `kW`, `kernel_width` - kernel width
   - `kH`, `kernel_height` - kernel height
   - `kD`, `kernel_depth` - kernel depth

 - **AUDIO**:
   - `B` or `batch` - batch index
   - `N` or `channel_count` - channel count
   - `C` or `channel` - audio channel
   - `S` or `sample` - current sample
   - `T` or `sample_count` - audio length in samples
   - `R` or `sample_rate` - sample rate used for the output (from the first connected input)
   - `V{N}sr` and `V{N}_sample_rate` - sample rate of input `V{N}` (defaults to `44100` if omitted in the audio dict).
   - `V{N}_waveform` - the normalized waveform used by the current expression; this is also `V{N}`.
   - `V{N}_metadata` exposes the complete audio dictionary, including any additional fields.
   - The output contains only `waveform` and `sample_rate`; other input fields can be read in the expression but are not copied to the output.

 - **VIDEO**
   - The visual expression uses image variables; `batch` and `batch_count` refer to frame index and frame count. The sound expression uses the AUDIO variables above.
   - `V{N}_images` is the normalized frame tensor used by the visual expression; it is also `V{N}` there.
   - `V{N}_audio` is the input audio mapping in the visual expression and the normalized waveform in the sound expression.
   - `V{N}sr` is the sample rate of input `V{N}`. `V{N}_frame_rate` is its frame rate as a number, including when the source stores a fraction.
   - `V{N}_metadata` exposes the video component mapping (`images`, `frame_rate`, `audio`, `metadata`, `alpha`); the video's own metadata dictionary is `V{N}_metadata["metadata"]`.
   - The output uses the computed frames and waveform, with frame rate and metadata from the first input used by the expressions. Other component fields can be read but are not copied to the output.
 - **NOISE**
   - refer to `IMAGE and LATENT` for most variables
   - `I`, `input_latent`, and `input_latent_samples` - latent sample tensor used as input to generate noise
   - `input_latent_metadata` - the complete input latent dictionary; its valid-identifier fields (such as `input_latent_noise_mask` and `input_latent_batch_index`) are also available as `input_latent_{field}`.
   - `V{N}_seed` and `V{N}_metadata` (`{"seed": ...}`) - seed of input noise generator `V{N}` (always present on ComfyUI noise objects).
 - **GUIDER**
   - refer to `IMAGE and LATENT`
   - `sigma` - current sigma value
   - `seed` - seed used for noise generation
   - `steps` - total number of sampling steps
   - `current_step` - current step index, `0..steps`
   - `sample` - tensor input to guider or output from sampling
   - `model_options` - runtime `model_options` dict passed to the guider call (in the per-step expression).
   - `V{N}_metadata` and matching `V{N}_{field}` variables (available in both expressions without invoking the guider):
     - Always present on ComfyUI `CFGGuider`: `V{N}_cfg`, `V{N}_model_options`, `V{N}_original_conds`.
     - Present during sampling when attached: `V{N}_conds`.
 - **CURVE**
   - In both `decomposed` and `function` modes, each curve `V{N}` always exposes `V{N}_points` (`[N, 2]` control-point tensor), `V{N}_interpolation` (e.g. `"linear"` or `"monotone_cubic"`), and `V{N}_metadata` (`{"points": ..., "interpolation": ...}`).
   - In `decomposed` mode, `function_expression` sees the updated `V0_points` / `V0_metadata` if `points_expression` modified `V0`.

## Selective Guider Math (runtime hooks)

Connect this node after a Guider and send its output Guider to the sampler. The expression runs on selected model activations when sampling invokes the corresponding hook; it changes those activations for that call, not the model weights. Hooks only run when the model exposes the relevant ComfyUI patch point. The second output is the More Math stack, which can be passed to another stack-aware node.

- `hook_target` selects `all`, `dit_block`, `unet_block`, `input_block`, `input_block_after_skip`, `output_block`, `middle_patch`, `middle_block`, `post_input`, `noise_refiner`, `attn_input`, `attn_q`, `attn_k`, `attn_v`, `attn1`, `attn2`, `double_block_attn`, `single_block_attn`, `model_begin`, or `model_end`.
- By default, non-negative `layer_x` selects that index; negative values count from the end only when the hook can determine the total layer count. Enable `all_layers` to apply the selected target to every matching layer instead. For example, choose `double_block_attn` and enable `all_layers` to process every double-block attention output.
- For guiders with `original_conds`, base conditions are restored before reattaching hooks to avoid hook accumulation across reruns/interrupted runs.
- Hook paths include:
  - Attention projections (`attn_input`, `attn_q`, `attn_k`, `attn_v`) and attention outputs (`attn1`, `attn2`, `double_block_attn`, `single_block_attn`). An output may also be labeled `attn_unknown`; it is reached by `all`, not a selectable target.
  - DiT block outputs (`dit_block`), transformed after the original block runs.
  - UNet patches: `unet_block` applies the available broad UNet patches, including timestep embedding; individual targets are `input_block`, `input_block_after_skip`, `output_block`, `middle_patch`, and `middle_block`.
  - Post-input image/text streams (`post_input`), Lumina noise-refiner layers (`noise_refiner`), and diffusion-model edges (`model_begin`, `model_end`).
- `all` registers every applicable hook. At attention calls it applies the expression to Q, K, and V before attention and to the attention output afterward. `attn_input` and `attn_q`/`attn_k`/`attn_v` modify projections only; `attn1`, `attn2`, `double_block_attn`, and `single_block_attn` modify attention outputs only.
- Hook availability depends on the model architecture and the patch points it exposes. For example, `noise_refiner` applies only to models with that patch point.
- `inp` is the tensor currently being transformed. For attention-input hooks it is the selected projected Q/K/V tensor; `q`, `k`, and `v` expose the projected attention tensors. For attention-output hooks, `inp` is the attention result. `attention_mask` exposes the optional mask passed to the attention call.
- `post_input` applies the expression independently to each available `img` and `txt` stream after model input projections; models may provide only one of them.
- `input_block` runs before an input block's output is saved for the skip connection. `input_block_after_skip` runs after that save and changes the continuing hidden state, not the saved skip tensor. `output_block` runs before the output block's hidden state is merged with its skip tensor. `middle_patch` runs at supported transformer middle patches; `middle_block` runs after the complete UNet middle module.

### Conditioning side

When the Guider exposes `original_conds`, hooks are attached separately to positive and negative conditions. Otherwise, side information is inferred from runtime conditioning metadata when available.

- `cond_side`: `"positive"`, `"negative"`, `"mixed"`, or `"unknown"`.
- `cond_index`: `0` for positive, `1` for negative, and `-1` for mixed or unknown.
- `is_positive` and `is_negative`: `1.0` for the matching side, otherwise `0.0`.

### Variable reference (`SelectiveGuiderMathNode`)

The following variables are available in `Expression`.

| Variable | Type | Description |
|---|---|---|
| `inp` | tensor | Current tensor received by the active hook. |
| `sample` | tensor | Alias of `inp`. |
| `F0..Fn` | float/tensor | Individual float inputs from the node. |
| `F` | list/tensor | Collection of all float inputs. |
| `D0..Dn` | tensor | Per-dimension index tensors from `generate_dim_variables`. |
| `S0..Sn` | float | Per-dimension sizes from `generate_dim_variables`. |
| `hook_kind` | string | Active hook identifier, including `attn_input`, `attn_q`/`attn_k`/`attn_v`, attention output kinds, `dit_block`, UNet patch kinds, `post_input`, `noise_refiner`, and model edges. |
| `hook_domain` | string | High-level domain: `attention`, `attention_input`, `diffusion`, or `unknown`. |
| `stream_name` | string | `img` or `txt` for `post_input` hooks. |
| `attn_kind` | string | Attention kind: `attn1`, `attn2`, `double_block_attn`, `single_block_attn`, `attn_unknown`, or `none` outside attention hooks. |
| `transformer_index` | float | Attention sub-block index inside a UNet block; falls back to `layer_id` when unavailable. |
| `is_attn1` | float (0/1) | `1` when current hook is `attn1`, else `0`. |
| `is_attn2` | float (0/1) | `1` when current hook is `attn2`, else `0`. |
| `is_attn1_hook` | float (0/1) | `1` when `attn_kind=="attn1"`, else `0`. |
| `is_attn2_hook` | float (0/1) | `1` when `attn_kind=="attn2"`, else `0`. |
| `is_dit` | float (0/1) | `1` when current hook is DiT block hook, else `0`. |
| `is_unet_block` | float (0/1) | `1` when current hook is UNet block hook, else `0`. |
| `is_time_emb` | float (0/1) | `1` when current hook is timestep embedding entry (`block_name=="time_emb"`), else `0`. |
| `block_name` | string | Block/stage name (`input`, `middle`, `output`, `time_emb`, `model`, DiT block type, etc.). |
| `layer_id` | float | Numeric block/layer id used by current hook context. |
| `layer` | float | Alias of `layer_id`. |
| `i` | float | Alias of `layer_id`. |
| `layer_key` | string | Composite identifier for debug/filtering (for example `output.6.attn2.0`, `unet.unet_block.time_emb.0`, `model.begin`). |
| `total_blocks` | float | Total blocks in stream if available, otherwise `-1`. |
| `has_qkv` | float (0/1) | `1` in attention hooks where `q/k/v` are valid; `0` in diffusion/block hooks. |
| `q` | tensor | Query tensor in attention hooks; fallback placeholder otherwise. |
| `k` | tensor | Key tensor in attention hooks; fallback placeholder otherwise. |
| `v` | tensor | Value tensor in attention hooks; fallback placeholder otherwise. |
| `attention_mask` | tensor or `none` | Optional attention mask supplied to the attention call; its meaning and layout depend on the model. |
| `heads` | float | Number of attention heads (attention hooks only, else `0`). |
| `dim_head` | float | Per-head channel size (`q.shape[-1] / heads`) when available. |
| `activations_shape` | list | Raw shape from transformer context. Empty list if unavailable. |
| `activation_b` | float | Batch dimension from `activations_shape[0]` (or `-1`). |
| `activation_c` | float | Channel dimension from `activations_shape[1]` (or `-1`). |
| `activation_h` | float | Height dimension from `activations_shape[2]` (or `-1`). |
| `activation_w` | float | Width dimension from `activations_shape[3]` (or `-1`). |
| `attn_mode` | string | Legacy compatibility field (default `unknown`). |
| `attention_relation` | string | Inferred `self`, `cross`, or `unknown`; use only when `has_qkv` is `1`. The inference compares query and key token counts, so it is a heuristic, not a guarantee of model semantics. |
| `is_self_attention` | float (0/1) | Heuristic self-attention flag; use only when `has_qkv` is `1`. |
| `is_cross_attention` | float (0/1) | Heuristic cross-attention flag; use only when `has_qkv` is `1`. |
| `has_context` | float (0/1) | Indicates a key/context tensor is present; meaningful for attention hooks when `has_qkv` is `1`. |
| `query_tokens` | float | Query sequence length; meaningful for attention hooks when `has_qkv` is `1`. |
| `context_tokens` | float | Key/context sequence length; meaningful for attention hooks when `has_qkv` is `1`. |
| `value_tokens` | float | Value sequence length; meaningful for attention hooks when `has_qkv` is `1`. |
| `activation_rank` | float | Rank of `activations_shape` (`0` when the shape is unavailable). |
| `activation_t` | float | Temporal dimension for video-like activations (`-1` if unavailable). |
| `img`, `img_input`, `txt`, `pe`, `vec`, `x` | tensor | Lumina noise-refiner values, available only for `hook_kind=="noise_refiner"`. |

#### Practical notes

- On SD1.x, a UNet block can contain multiple transformer sub-blocks, so the same `layer_id` may be hit repeatedly. `transformer_index` distinguishes those sub-blocks.
- For timestep-embedding edits, select `unet_block`, set `layer_x=0`, and filter with `block_name=="time_emb"` (or `layer_key=="unet.unet_block.time_emb.0"`).
- For model-edge hooks, filter by `hook_kind=="model_begin"` or `hook_kind=="model_end"`.
- `attn_input` runs the expression separately for Q, K, and V, so it may run three times per attention call. Use `attn_q`, `attn_k`, or `attn_v` to edit only one projection.
- For model input stream edits use `hook_target=="post_input"`; `stream_name` identifies whether `inp` is the image or text stream.
- Use `input_block_after_skip` to modify the continuing input-block stream without changing the saved skip tensor.
- Noise-refiner hooks are architecture-specific and run after each supported refiner block.
- For model-agnostic expressions, guard attention-only logic with `has_qkv`; other useful guards include `is_dit`, `is_unet_block`, `is_attn1`, and `is_attn2`.
- `attn2` is a hook label and does not guarantee cross-attention. `attention_relation` and the self/cross flags are inferred from token lengths and may not reflect model semantics.
