import QtQuick
import org.kde.ksvg 1.0 as KSvg
import org.kde.plasma.components as PC

Rectangle {
    id: canvas
    width: 1280
    height: 870
    property bool darkPreview: previewDark
    color: darkPreview ? "#11191a" : "#dcebed"

    property color ink: darkPreview ? "#c2d9dc" : "#183a44"
    property color muted: darkPreview ? "#91a9ad" : "#58727a"
    property color shellInk: "#f2f8f7"
    property color shellMuted: darkPreview ? "#a6bec0" : "#e6f1f1"
    property string panelSvg: "widgets/panel-background"
    property string dialogSvg: "dialogs/background"
    property string widgetSvg: "widgets/background"
    property string transientDialogSvg: "translucent/dialogs/background"
    property string tooltipSvg: "widgets/tooltip"
    property string buttonSvg: "widgets/button"
    property string itemSvg: "widgets/viewitem"
    property string editSvg: "widgets/lineedit"

    Component.onCompleted: {
        KSvg.ImageSet.basePath = themeBase
        KSvg.ImageSet.imageSetName = themeName
        Qt.callLater(function() {
            console.log("KSvg image set", KSvg.ImageSet.imageSetName, KSvg.ImageSet.basePath,
                        "frame current", panelFrame.fromCurrentImageSet,
                        "status", panelFrame.status)
        })
    }

    Text {
        x: 34; y: 20
        text: darkPreview ? "Tactile Dark · KSvg frame rendering" : "Tactile Light · KSvg frame rendering"
        color: canvas.ink; font.pixelSize: 23; font.bold: true
    }
    Text {
        x: 36; y: 54
        text: "Plasma 6's own frame renderer · panel shown at 44 px"
        color: canvas.muted; font.pixelSize: 13
    }

    KSvg.FrameSvgItem {
        id: panelFrame
        x: 36; y: 88; width: 1208; height: 44
        imagePath: canvas.panelSvg
    }
    Text { x: 56; y: 101; text: "Applications"; color: canvas.shellInk; font.pixelSize: 14; font.bold: true }
    Text { x: 198; y: 101; text: "Places"; color: canvas.shellInk; font.pixelSize: 14 }
    Text { x: 276; y: 101; text: "System Settings"; color: canvas.shellInk; font.pixelSize: 14 }
    Text { x: 1085; y: 101; text: "Network   Audio   10:42"; color: canvas.shellInk; font.pixelSize: 12 }

    KSvg.FrameSvgItem {
        id: launcherFrame
        x: 44; y: 181; width: 430; height: 450
        imagePath: canvas.transientDialogSvg
        Component.onCompleted: console.log("Launcher dialog content margins:", margins.left, margins.top, margins.right, margins.bottom)
    }
    Text { x: 72; y: 209; text: "Launcher · native blur variant"; color: canvas.shellInk; font.pixelSize: 18; font.bold: true }
    KSvg.FrameSvgItem { x: 70; y: 232; width: 376; height: 44; imagePath: canvas.editSvg; prefix: "base" }
    Text { x: 87; y: 246; text: "Search apps · typed text in dark teal"; color: canvas.ink; font.pixelSize: 12 }
    Item {
        id: searchField
        x: 70; y: 280; width: 376; height: 44
        KSvg.FrameSvgItem { anchors.fill: parent; imagePath: canvas.editSvg; prefix: "base" }
        KSvg.FrameSvgItem {
            anchors {
                fill: parent
                leftMargin: -margins.left
                topMargin: -margins.top
                rightMargin: -margins.right
                bottomMargin: -margins.bottom
            }
            imagePath: canvas.editSvg; prefix: "hover"
            Component.onCompleted: console.log("Kickoff search hover expansion:", margins.left, margins.top, margins.right, margins.bottom)
        }
        KSvg.FrameSvgItem {
            anchors {
                fill: parent
                leftMargin: -margins.left
                topMargin: -margins.top
                rightMargin: -margins.right
                bottomMargin: -margins.bottom
            }
            imagePath: canvas.editSvg; prefix: "focusframe"
        }
    }
    Text { x: 87; y: 294; text: "Search apps · hover / focus"; color: canvas.ink; font.pixelSize: 12 }
    KSvg.FrameSvgItem { x: 70; y: 331; width: 376; height: 34; imagePath: canvas.itemSvg; prefix: "normal" }
    Text { x: 88; y: 342; text: "Resting row · raised"; color: canvas.shellInk; font.pixelSize: 12 }
    KSvg.FrameSvgItem { x: 70; y: 372; width: 376; height: 34; imagePath: canvas.itemSvg; prefix: "hover" }
    Text { x: 88; y: 383; text: "Hovered row"; color: canvas.shellInk; font.pixelSize: 12 }
    KSvg.FrameSvgItem { x: 70; y: 413; width: 376; height: 34; imagePath: canvas.itemSvg; prefix: "selected" }
    Text { x: 88; y: 424; text: "Selected row"; color: canvas.shellInk; font.pixelSize: 12; font.bold: true }
    Text { x: 72; y: 456; text: "Raised and pressed button states"; color: canvas.shellInk; font.pixelSize: 14; font.bold: true }
    KSvg.FrameSvgItem { x: 70; y: 474; width: 168; height: 48; imagePath: canvas.buttonSvg; prefix: "normal" }
    Text { x: 126; y: 491; text: "Apply"; color: canvas.ink; font.pixelSize: 12; font.bold: true }
    Item {
        id: hoverButton
        x: 252; y: 474; width: 168; height: 48
        KSvg.FrameSvgItem { anchors.fill: parent; imagePath: canvas.buttonSvg; prefix: "normal" }
        KSvg.FrameSvgItem {
            anchors {
                fill: parent
                leftMargin: -margins.left
                topMargin: -margins.top
                rightMargin: -margins.right
                bottomMargin: -margins.bottom
            }
            imagePath: canvas.buttonSvg; prefix: "hover"
            Component.onCompleted: console.log("Button hover expansion:", margins.left, margins.top, margins.right, margins.bottom)
        }
    }
    Text { x: 286; y: 491; text: "Hover"; color: canvas.ink; font.pixelSize: 12; font.bold: true }
    Text { x: 72; y: 535; text: "Hover keeps the existing face, scale and focus styling."; color: canvas.shellMuted; font.pixelSize: 10 }
    Text { x: 72; y: 558; text: "Flat toolbar buttons · idle / hover / pressed / focus"; color: canvas.shellMuted; font.pixelSize: 10 }
    KSvg.FrameSvgItem { x: 70; y: 574; width: 42; height: 42; imagePath: canvas.buttonSvg; prefix: "shadow" }
    KSvg.FrameSvgItem { x: 122; y: 574; width: 42; height: 42; imagePath: canvas.buttonSvg; prefix: "toolbutton-hover" }
    KSvg.FrameSvgItem { x: 174; y: 574; width: 42; height: 42; imagePath: canvas.buttonSvg; prefix: "toolbutton-pressed" }
    KSvg.FrameSvgItem { x: 226; y: 574; width: 42; height: 42; imagePath: canvas.buttonSvg; prefix: "toolbutton-focus" }
    Text { x: 77; y: 620; text: "idle"; color: canvas.shellMuted; font.pixelSize: 9 }
    Text { x: 126; y: 620; text: "hover"; color: canvas.shellMuted; font.pixelSize: 9 }
    Text { x: 177; y: 620; text: "pressed"; color: canvas.shellMuted; font.pixelSize: 9 }
    Text { x: 230; y: 620; text: "focus"; color: canvas.shellMuted; font.pixelSize: 9 }

    KSvg.FrameSvgItem {
        x: 520; y: 181; width: 710; height: 450
        imagePath: canvas.widgetSvg
    }
    Text { x: 550; y: 209; text: "System Settings · appearance"; color: canvas.shellInk; font.pixelSize: 18; font.bold: true }
    Text { x: 550; y: 244; text: "Bevels, selection states and controls at their native Plasma asset dimensions."; color: canvas.shellMuted; font.pixelSize: 12 }
    KSvg.FrameSvgItem { x: 552; y: 268; width: 640; height: 42; imagePath: canvas.buttonSvg; prefix: "normal" }
    Text { x: 570; y: 282; text: "Button normal"; color: canvas.ink; font.pixelSize: 12 }
    KSvg.FrameSvgItem { x: 552; y: 318; width: 640; height: 42; imagePath: canvas.buttonSvg; prefix: "hover" }
    Text { x: 570; y: 332; text: "Button hover · B"; color: canvas.ink; font.pixelSize: 12 }
    KSvg.FrameSvgItem { x: 552; y: 368; width: 640; height: 42; imagePath: canvas.buttonSvg; prefix: "pressed" }
    Text { x: 570; y: 382; text: "Button pressed"; color: canvas.ink; font.pixelSize: 12 }
    KSvg.FrameSvgItem { x: 552; y: 418; width: 640; height: 42; imagePath: canvas.editSvg; prefix: "focus" }
    Text { x: 570; y: 432; text: "Focused field"; color: canvas.ink; font.pixelSize: 12 }
    KSvg.FrameSvgItem { x: 552; y: 468; width: 640; height: 42; imagePath: canvas.itemSvg; prefix: "selected+hover" }
    Text { x: 570; y: 482; text: "Selected + hovered"; color: canvas.shellInk; font.pixelSize: 12; font.bold: true }
    KSvg.FrameSvgItem { x: 552; y: 518; width: 640; height: 32; imagePath: canvas.buttonSvg; prefix: "disabled" }
    Text { x: 570; y: 527; text: "Disabled button"; color: canvas.muted; font.pixelSize: 11 }

    KSvg.FrameSvgItem { x: 44; y: 650; width: 1186; height: 180; imagePath: canvas.tooltipSvg }
    Text { x: 70; y: 670; text: "Shell controls"; color: canvas.shellInk; font.pixelSize: 16; font.bold: true }
    Text { x: 70; y: 696; text: "Dropdown"; color: canvas.shellMuted; font.pixelSize: 11 }
    KSvg.FrameSvgItem { x: 70; y: 714; width: 170; height: 40; imagePath: canvas.buttonSvg; prefix: "normal" }
    Text { x: 87; y: 727; text: "Appearance"; color: canvas.ink; font.pixelSize: 12 }
    Text { x: 218; y: 727; text: "⌄"; color: canvas.ink; font.pixelSize: 13 }
    Text { x: 280; y: 696; text: "Slider"; color: canvas.shellMuted; font.pixelSize: 11 }
    PC.Slider { x: 280; y: 715; width: 210; height: 38; from: 0; to: 100; value: 55 }
    Text { x: 280; y: 756; text: "Plasma Slider component · 9-slice groove"; color: canvas.shellMuted; font.pixelSize: 9 }
    Text { x: 528; y: 696; text: "Switch"; color: canvas.shellMuted; font.pixelSize: 11 }
    KSvg.FrameSvgItem { x: 528; y: 718; width: 70; height: 30; imagePath: "widgets/switch"; prefix: "inactive" }
    KSvg.SvgItem { x: 531; y: 721; width: 24; height: 24; imagePath: "widgets/switch"; elementId: "handle" }
    KSvg.FrameSvgItem { x: 624; y: 718; width: 70; height: 30; imagePath: "widgets/switch"; prefix: "active" }
    KSvg.SvgItem { x: 663; y: 721; width: 24; height: 24; imagePath: "widgets/switch"; elementId: "handle" }
    Text { x: 840; y: 696; text: "Progress"; color: canvas.shellMuted; font.pixelSize: 11 }
    PC.ProgressBar { x: 840; y: 721; width: 340; height: 26; from: 0; to: 100; value: 62 }
    Text { x: 70; y: 806; text: "KDE KSvg and Plasma Slider component render the shipped assets."; color: canvas.shellMuted; font.pixelSize: 11 }

    Item {
        x: 870; y: 762; width: 300; height: 54
        KSvg.FrameSvgItem {
            anchors {
                fill: parent
                leftMargin: -margins.left
                topMargin: -margins.top
                rightMargin: -margins.right
                bottomMargin: -margins.bottom
            }
            imagePath: "solid/widgets/tooltip"; prefix: "shadow"
        }
        KSvg.FrameSvgItem { anchors.fill: parent; imagePath: "solid/widgets/tooltip" }
        Text { anchors.centerIn: parent; text: "Applet tooltip · halo check"; color: canvas.shellInk; font.pixelSize: 12 }
    }

    Text { x: 552; y: 558; text: "Applet header controls · idle / hover / pressed / focus"; color: canvas.shellMuted; font.pixelSize: 10 }
    KSvg.SvgItem { x: 552; y: 574; width: 42; height: 42; imagePath: "widgets/actionbutton"; elementId: "normal" }
    KSvg.SvgItem { x: 604; y: 574; width: 42; height: 42; imagePath: "widgets/actionbutton"; elementId: "hover" }
    KSvg.SvgItem { x: 656; y: 574; width: 42; height: 42; imagePath: "widgets/actionbutton"; elementId: "pressed" }
    KSvg.SvgItem { x: 708; y: 574; width: 42; height: 42; imagePath: "widgets/actionbutton"; elementId: "focus" }
    Text { x: 557; y: 620; text: "idle"; color: canvas.shellMuted; font.pixelSize: 9 }
    Text { x: 608; y: 620; text: "hover"; color: canvas.shellMuted; font.pixelSize: 9 }
    Text { x: 657; y: 620; text: "pressed"; color: canvas.shellMuted; font.pixelSize: 9 }
    Text { x: 710; y: 620; text: "focus"; color: canvas.shellMuted; font.pixelSize: 9 }
    PC.ToolButton { x: 870; y: 574; width: 300; height: 42; text: "Native Plasma ToolButton · idle"; icon.name: "configure" }

    Text { x: 44; y: 854; text: "44 px panel preview · popup, widget, and tooltip surfaces rendered with KSvg"; color: canvas.muted; font.pixelSize: 12 }
}
