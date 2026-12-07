import QtQuick
import InvenesisPortfolio
import ".."

Item {
    id: plasmaRoot
    clip: true

    property color color: Theme.paletteAccent
    property real speed: 0.18
    property real scale: 1.1
    property real effectOpacity: 0.55
    property bool mouseInteractive: true
    property bool running: true

    property real internalTime: 0.0
    property real mouseX: width * 0.5
    property real mouseY: height * 0.5

    function reset() {
        internalTime = 0.0;
    }

    // Throttle plasma shader updates (~30 FPS) to keep WASM main thread responsive during scroll
    Timer {
        interval: 33
        repeat: true
        running: plasmaRoot.running
        onTriggered: {
            plasmaRoot.internalTime += 0.033;
        }
    }

    MouseArea {
        id: mouseArea
        anchors.fill: parent
        hoverEnabled: plasmaRoot.mouseInteractive
        acceptedButtons: Qt.NoButton

        onPositionChanged: function(mouse) {
            if (plasmaRoot.mouseInteractive) {
                plasmaRoot.mouseX = mouse.x;
                plasmaRoot.mouseY = plasmaRoot.height - mouse.y;
            }
        }
    }

    // Render 40-step raymarch shader at 0.4x resolution and upscale smoothly (~6.25x fewer fragment passes)
    ShaderEffect {
        id: effect
        x: 0
        y: 0
        width: Math.max(1, Math.round(plasmaRoot.width * 0.4))
        height: Math.max(1, Math.round(plasmaRoot.height * 0.4))
        scale: 2.5
        transformOrigin: Item.TopLeft
        smooth: true

        readonly property vector2d iResolution: Qt.vector2d(width, height)
        readonly property real iTime: plasmaRoot.internalTime
        readonly property vector3d uCustomColor: Qt.vector3d(plasmaRoot.color.r, plasmaRoot.color.g, plasmaRoot.color.b)
        readonly property real uUseCustomColor: 1.0
        readonly property real uSpeed: plasmaRoot.speed
        readonly property real uDirection: 1.0
        readonly property real uScale: Math.max(0.01, plasmaRoot.scale)
        readonly property real uOpacity: plasmaRoot.effectOpacity
        readonly property vector2d uMouse: Qt.vector2d(plasmaRoot.mouseX * 0.4, plasmaRoot.mouseY * 0.4)
        readonly property real uMouseInteractive: plasmaRoot.mouseInteractive ? 1.0 : 0.0

        fragmentShader: "qrc:/InvenesisPortfolio/assets/plasma.frag.qsb"
    }
}
