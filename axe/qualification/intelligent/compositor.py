"""Single-factor visual ablation. Diagnostic only; never a production candidate."""
def patch_compositor(source,replace_once):
 # Eliminate large decorative shadows in the test page without hiding controls or video.
 # This deliberately changes appearance and is not eligible for automatic promotion.
 style='<style id="axe-compositor-probe">.chapter, .chapter *, footer, #info {text-shadow:none!important;box-shadow:none!important;backdrop-filter:none!important;}</style>'
 return replace_once(source,'</head>',style+'</head>')
