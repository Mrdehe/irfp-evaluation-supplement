# Geometry notes

These notes explain the normalization, camera intrinsics, and contrast conventions used in Section III-B.

## Depth and canonical intrinsics

The fixed depth prior comes from [Depth Anything V2 Large](https://github.com/DepthAnything/Depth-Anything-V2), applied to the paired visible views in the controlled benchmark and to thermal crops on DSERT-RoLL. Per-image min–max normalization of relative inverse depth uses a denominator offset of 10⁻⁶. For a canonical image of width W0 and height H0, the principal point is (W0/2, H0/2). With square pixels and a 50° vertical field of view, each focal length is H0/[2 tan(25°)] pixels.

## Intrinsics after cropping and scaling

Let the crop start at pixel coordinates (x0, y0) in the rectified source image. Let sx and sy be the horizontal and vertical resize factors. The adjusted focal lengths are fx' = sx fx and fy' = sy fy. The adjusted principal point is cx' = sx (cx − x0), cy' = sy (cy − y0). Substitution into the normalized pixel-coordinate expression shows that the viewing directions are preserved when the image and the camera parameters undergo the same crop and resize.

## Ray endpoint heights in DSERT-RoLL

Under the DSERT-RoLL crop geometry, retained rays reach a maximum endpoint height of 78.4 m. This height is computed across the retained evaluation rays after cropping, resizing, and adjusting camera intrinsics.

## Contrast interpretation

For transmission $t$ and constant effective path intensity $L_{\mathrm{path}}$, write the rendered intensity as $X_{\mathrm{fog}} = tX_0 + (1-t)L_{\mathrm{path}}$, where $X_0$ is the original thermal intensity. The product rule gives $\nabla X_{\mathrm{fog}} = t\nabla X_0 + (X_0-L_{\mathrm{path}})\nabla t$. The first term attenuates the original contrast. The second depends on the contrast between the scene and the path where transmission varies spatially. This is the image-domain interpretation of the thermal rendering equation in the paper.
