cmake_minimum_required(VERSION 3.16)

project(MaximeAlessandriPortfolio VERSION 1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Discover Qt 6 Gui, Qml, Quick, and Quick3D packages
find_package(Qt6 REQUIRED COMPONENTS Gui Qml Quick Quick3D Quick3DAssetUtils)

qt_standard_project_setup()

# Font assets: use subsetted fonts for Emscripten WASM while preserving exact QRC aliases
set(_PORTFOLIO_FONT_NAMES
    "CormorantGaramond[wght].ttf"
    "CormorantGaramond-Italic[wght].ttf"
    "JetBrainsMono-Regular.ttf"
    "JetBrainsMono-Bold.ttf"
    "Inter-VariableFont.ttf"
    "Inter-Italic-VariableFont.ttf"
    "MaterialSymbolsOutlined.ttf"
)
set(_PORTFOLIO_FONT_RESOURCES)
foreach(_font_name IN LISTS _PORTFOLIO_FONT_NAMES)
    if(EMSCRIPTEN AND EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/assets/fonts_wasm/${_font_name}")
        set(_font_src "assets/fonts_wasm/${_font_name}")
        set_source_files_properties("${_font_src}" PROPERTIES QT_RESOURCE_ALIAS "assets/fonts/${_font_name}")
    else()
        set(_font_src "assets/fonts/${_font_name}")
    endif()
    list(APPEND _PORTFOLIO_FONT_RESOURCES "${_font_src}")
endforeach()

# Define Binary Resources (Fonts, High-Res Portraits, and Media)
set(ASSET_RESOURCES
    ${_PORTFOLIO_FONT_RESOURCES}
    assets/images/Maxime-Alessandri-BW.jpeg
    assets/plasma.frag.qsb
)

# Define QML Source Hierarchy
set(QML_SOURCES
    Main.qml
    Theme.qml
    components/PlasmaBackground.qml
    components/HeroSection.qml
    components/ContactModal.qml
    components/BrandEmblem.qml
    components/LogoShowcaseModal.qml
    controls/CustomButton.qml
    controls/TelemetryBadge.qml
    controls/AccentSlider.qml
    components/demos/DemosShowcase.qml
    components/demos/ClientPortalWorkflowDemo.qml
    components/demos/ExcelImportPreviewOverlay.qml
    components/demos/PortalCompoundSpreadsheet.qml
    components/demos/PortalTsvPasteOverlay.qml
    components/demos/PortalResultsBrowserStage.qml
    components/demos/PlateVisualizerDemo.qml
    components/demos/DoseResponseDemo.qml
    components/demos/RoboticArmDemo.qml
    components/demos/GwlGeneratorDemo.qml
    components/demos/fluent3d/TecanWorkstationView.qml
    components/demos/fluent3d/LiHaArm.qml
    components/demos/fluent3d/RomaArm.qml
    components/demos/fluent3d/Mca96Arm.qml
    components/demos/fluent3d/HeroAnimationController.qml
    views/ExecutiveSummaryView.qml
    views/CompetenciesView.qml
    views/ArchitectureDeepDiveView.qml
    views/PublicationsView.qml
    views/CareerTimelineView.qml
)

# Add Executable Target
qt_add_executable(MaximeAlessandriPortfolio
    main.cpp
    AppConfig.h
)

# Register Theme.qml as a QML Singleton
set_source_files_properties(Theme.qml PROPERTIES QT_QML_SINGLETON_TYPE TRUE)

if(EMSCRIPTEN)
    set(_QML_IMPORT_SCAN_ARG NO_IMPORT_SCAN)
else()
    set(_QML_IMPORT_SCAN_ARG)
endif()

# Package QML Module with embedded assets
qt_add_qml_module(MaximeAlessandriPortfolio
    URI InvenesisPortfolio
    VERSION 1.0
    RESOURCE_PREFIX "/"
    ${_QML_IMPORT_SCAN_ARG}
    SOURCES
        AppConfig.h
    QML_FILES
        ${QML_SOURCES}
    RESOURCES
        ${ASSET_RESOURCES}
)

# Link Qt 6 runtime dependencies
target_link_libraries(MaximeAlessandriPortfolio
    PRIVATE
        Qt6::Gui
        Qt6::Qml
        Qt6::Quick
        Qt6::Quick3D
        Qt6::Quick3DAssetUtils
)

# WebAssembly Optimization Flags
set(WASM_PRELOAD_ASSETS_DIR "" CACHE PATH "Optional directory of 3D .glb assets to preload into Emscripten VFS at /assets")

if(EMSCRIPTEN)
    target_link_libraries(MaximeAlessandriPortfolio PRIVATE
        Qt6::qtquick2plugin
        Qt6::qmlplugin
        Qt6::modelsplugin
        Qt6::quickwindow
        Qt6::qquicklayoutsplugin
        Qt6::qquick3dplugin
        Qt6::qtquick3dassetutilsplugin
    )
    qt_import_plugins(MaximeAlessandriPortfolio
        EXCLUDE_BY_TYPE imageformats iconengines vectorimageformats tls
        INCLUDE Qt6::QJpegPlugin
    )
    target_compile_options(MaximeAlessandriPortfolio PRIVATE
        $<$<NOT:$<CONFIG:Debug>>:-Oz>
    )
    target_link_options(MaximeAlessandriPortfolio PRIVATE
        $<$<NOT:$<CONFIG:Debug>>:-Oz>
        "-sASSERTIONS=0"
        "-sALLOW_MEMORY_GROWTH=1"
        "-sMAXIMUM_MEMORY=1073741824"
        "-sINITIAL_MEMORY=134217728"
        "-sNO_DISABLE_EXCEPTION_CATCHING"
    )

    if(WASM_PRELOAD_ASSETS_DIR AND EXISTS "${WASM_PRELOAD_ASSETS_DIR}")
        file(TO_CMAKE_PATH "${WASM_PRELOAD_ASSETS_DIR}" _wasm_assets_cmake)
        target_link_options(MaximeAlessandriPortfolio PRIVATE
            "SHELL:--preload-file ${_wasm_assets_cmake}@/assets"
        )
    endif()
endif()
