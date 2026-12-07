import QtQuick
import InvenesisPortfolio
import ".."

Item {
    id: control

    property real from: 0.0
    property real to: 1.0
    property real value: 0.0
    property real stepSize: 0.0

    readonly property real visualPosition: to > from ? Math.max(0.0, Math.min(1.0, (value - from) / (to - from))) : 0.0
    readonly property bool pressed: dragArea.pressed
    readonly property bool hovered: dragArea.containsMouse

    signal moved()

    implicitWidth: 200
    implicitHeight: 24
    activeFocusOnTab: true

    Accessible.role: Accessible.Slider

    function updateFromX(mx) {
        var usableWidth = Math.max(1.0, control.width - handleItem.width);
        var ratio = Math.max(0.0, Math.min(1.0, (mx - handleItem.width * 0.5) / usableWidth));
        var nextVal = control.from + ratio * (control.to - control.from);
        if (control.stepSize > 0.0) {
            var steps = Math.round((nextVal - control.from) / control.stepSize);
            nextVal = control.from + steps * control.stepSize;
            nextVal = Math.max(Math.min(control.from, control.to), Math.min(Math.max(control.from, control.to), nextVal));
        }
        if (nextVal !== control.value) {
            control.value = nextVal;
        }
        control.moved();
    }

    Item {
        x: 0
        y: (control.height - track.height) * 0.5
        width: control.width
        height: 4

        Rectangle {
            id: track
            anchors.fill: parent
            radius: 2
            color: Theme.bgSurface
            border.color: Theme.borderCard
            border.width: 0.5

            Rectangle {
                width: control.visualPosition * parent.width
                height: parent.height
                radius: 2
                color: Theme.paletteAccent
            }
        }
    }

    Rectangle {
        id: handleItem
        x: control.visualPosition * Math.max(0.0, control.width - width)
        y: (control.height - height) * 0.5
        width: 16
        height: 16
        radius: 8
        color: control.pressed ? Theme.cinnabarHover : (control.hovered ? Theme.terracottaGlow : Theme.paletteAccent)
        border.color: control.activeFocus ? Theme.textPrimary : Theme.bgVoid
        border.width: control.activeFocus ? 2 : 1.5

        scale: control.pressed ? 0.92 : (control.hovered ? 1.12 : 1.0)
        Behavior on scale { NumberAnimation { duration: 110; easing.type: Easing.OutQuad } }
    }

    MouseArea {
        id: dragArea
        anchors.fill: parent
        hoverEnabled: true
        preventStealing: true
        cursorShape: Qt.PointingHandCursor

        onPressed: function(mouse) {
            control.forceActiveFocus();
            control.updateFromX(mouse.x);
            mouse.accepted = true;
        }
        onPositionChanged: function(mouse) {
            if (pressed) {
                control.updateFromX(mouse.x);
                mouse.accepted = true;
            }
        }
    }
}
