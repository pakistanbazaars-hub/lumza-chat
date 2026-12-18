# Use the camera source's real orientation for all WebView call previews and conference tiles.
# Do not apply a horizontal reflection to a received stream.
s += """
<style id="v107CameraDirection">
#callOverlay .call-card .call-videos video#localCallVideo,
#callOverlay .call-card .call-videos video#remoteCallVideo,
#f1081Room[data-v107-layout] .f1081Tile video,
#f1081Room .f1081Stage video,
#f1093CallStrip video{transform:none!important;scale:none!important;rotate:none!important;direction:ltr!important;}
</style>
"""
