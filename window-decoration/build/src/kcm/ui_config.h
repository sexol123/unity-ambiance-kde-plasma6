/********************************************************************************
** Form generated from reading UI file 'config.ui'
**
** Created by: Qt User Interface Compiler version 6.10.2
**
** WARNING! All changes made in this file will be lost when recompiling UI file!
********************************************************************************/

#ifndef UI_CONFIG_H
#define UI_CONFIG_H

#include <QtCore/QVariant>
#include <QtWidgets/QApplication>
#include <QtWidgets/QCheckBox>
#include <QtWidgets/QComboBox>
#include <QtWidgets/QFormLayout>
#include <QtWidgets/QHBoxLayout>
#include <QtWidgets/QLabel>
#include <QtWidgets/QSlider>
#include <QtWidgets/QSpacerItem>
#include <QtWidgets/QSpinBox>
#include <QtWidgets/QTabWidget>
#include <QtWidgets/QToolButton>
#include <QtWidgets/QVBoxLayout>
#include <QtWidgets/QWidget>
#include <klocalizedstring.h>
#include "ExceptionListWidget.h"
#include "kcolorbutton.h"

QT_BEGIN_NAMESPACE

class Ui_Config
{
public:
    QVBoxLayout *verticalLayout;
    QTabWidget *tabWidget;
    QWidget *appearanceTab;
    QFormLayout *formLayout;
    QLabel *label;
    QComboBox *kcfg_TitleAlignment;
    QLabel *label_2;
    QComboBox *kcfg_ButtonSize;
    QLabel *label_3;
    QSpinBox *kcfg_ActiveOpacity;
    QLabel *label_4;
    QSpinBox *kcfg_InactiveOpacity;
    QLabel *label_10;
    QSpinBox *kcfg_CornerRadius;
    QCheckBox *kcfg_BottomCorners;
    QCheckBox *kcfg_SquareCornersTiled;
    QCheckBox *kcfg_UseCustomBorderColors;
    QHBoxLayout *kcfg_ActiveBorderColorIndentLayout;
    QSpacerItem *kcfg_ActiveBorderColorIndentSpacer;
    QFormLayout *kcfg_ActiveBorderColorFormLayout;
    QCheckBox *kcfg_ActiveBorderUsesAccent;
    QLabel *label_11;
    KColorButton *kcfg_ActiveBorderColor;
    QLabel *label_12;
    KColorButton *kcfg_InactiveBorderColor;
    QCheckBox *kcfg_OutlineActive;
    QCheckBox *kcfg_HideCaptionWhenLimitedSpace;
    QHBoxLayout *kcfg_MinWidthForCaptionIndentLayout;
    QSpacerItem *kcfg_MinWidthForCaptionIndentSpacer;
    QFormLayout *kcfg_MinWidthForCaptionFormLayout;
    QLabel *label_minWidthForCaption;
    QSpinBox *kcfg_MinWidthForCaption;
    QCheckBox *kcfg_ShowCaptionOnHover;
    QCheckBox *kcfg_AnimationsEnabled;
    QHBoxLayout *kcfg_AnimationsDurationIndentLayout;
    QSpacerItem *kcfg_AnimationsDurationIndentSpacer;
    QFormLayout *kcfg_AnimationsDurationFormLayout;
    QLabel *label_9;
    QSpinBox *kcfg_AnimationsDuration;
    QWidget *menuSearchTab;
    QFormLayout *formLayout_2;
    QCheckBox *kcfg_MenuAlwaysShow;
    QCheckBox *kcfg_SearchEnabled;
    QHBoxLayout *kcfg_ShowDisabledActionsIndentLayout;
    QSpacerItem *kcfg_ShowDisabledActionsIndentSpacer;
    QCheckBox *kcfg_ShowDisabledActions;
    QHBoxLayout *kcfg_SearchIgnoreTopLevelIndentLayout;
    QSpacerItem *kcfg_SearchIgnoreTopLevelIndentSpacer;
    QCheckBox *kcfg_SearchIgnoreTopLevel;
    QHBoxLayout *kcfg_SearchIgnoreSubMenusIndentLayout;
    QSpacerItem *kcfg_SearchIgnoreSubMenusIndentSpacer;
    QCheckBox *kcfg_SearchIgnoreSubMenus;
    QHBoxLayout *kcfg_SearchFuzzyMatchingIndentLayout;
    QSpacerItem *kcfg_SearchFuzzyMatchingIndentSpacer;
    QCheckBox *kcfg_SearchFuzzyMatching;
    QCheckBox *kcfg_HamburgerMenu;
    QLabel *label_5;
    QSpinBox *kcfg_MenuButtonHorzPadding;
    QCheckBox *kcfg_UseSystemMenuFont;
    QCheckBox *kcfg_UseSystemColors;
    QCheckBox *kcfg_MenusFollowDecorationColors;
    QWidget *shadowsTab;
    QFormLayout *formLayout_3;
    QLabel *label_6;
    QComboBox *kcfg_ShadowSize;
    QLabel *label_7;
    KColorButton *kcfg_ShadowColor;
    QLabel *label_8;
    QHBoxLayout *horizontalLayout;
    QSlider *kcfg_ShadowStrength;
    QSpinBox *spinShadowStrength;
    QWidget *otherTab;
    QFormLayout *formLayout_5;
    QHBoxLayout *horizontalLayout_2;
    QCheckBox *kcfg_LongPressEnabled;
    QToolButton *longPressInfoButton;
    QSpacerItem *horizontalSpacer_2;
    QHBoxLayout *kcfg_LongPressDurationIndentLayout;
    QSpacerItem *kcfg_LongPressDurationIndentSpacer;
    QFormLayout *kcfg_LongPressDurationFormLayout;
    QLabel *label_13;
    QSpinBox *kcfg_LongPressDuration;
    QCheckBox *kcfg_TilingPopupHoverEnabled;
    QHBoxLayout *kcfg_TilingPopupHoverDelayIndentLayout;
    QSpacerItem *kcfg_TilingPopupHoverDelayIndentSpacer;
    QFormLayout *kcfg_TilingPopupHoverDelayFormLayout;
    QLabel *tilingPopupHoverDelayLabel;
    QSpinBox *kcfg_TilingPopupHoverDelay;
    QCheckBox *kcfg_DragFromButtonsEnabled;
    QWidget *windowManagementTab;
    QFormLayout *windowManagementLayout;
    QCheckBox *kcfg_RememberWindowState;
    QWidget *windowRestorationOptions;
    QVBoxLayout *windowRestorationOptionsLayout;
    QCheckBox *kcfg_RememberWindowScreen;
    QCheckBox *kcfg_RememberWindowDesktop;
    QCheckBox *kcfg_UseKWinPlacementForAdditionalWindows;
    QCheckBox *kcfg_RestoreWindowTiling;
    QCheckBox *kcfg_ResizeOtherTiledWindows;
    QLabel *windowManagementConflictLabel;
    QWidget *exceptionsTab;
    QVBoxLayout *verticalLayout_exceptions;
    Material::ExceptionListWidget *exceptionsWidget;
    QSpacerItem *verticalSpacer;

    void setupUi(QWidget *Config)
    {
        if (Config->objectName().isEmpty())
            Config->setObjectName("Config");
        Config->resize(740, 749);
        verticalLayout = new QVBoxLayout(Config);
        verticalLayout->setObjectName("verticalLayout");
        verticalLayout->setContentsMargins(0, 0, 0, 0);
        tabWidget = new QTabWidget(Config);
        tabWidget->setObjectName("tabWidget");
        tabWidget->setUsesScrollButtons(false);
        tabWidget->setElideMode(Qt::TextElideMode::ElideNone);
        tabWidget->setDocumentMode(true);
        appearanceTab = new QWidget();
        appearanceTab->setObjectName("appearanceTab");
        formLayout = new QFormLayout(appearanceTab);
        formLayout->setObjectName("formLayout");
        formLayout->setLabelAlignment(Qt::AlignRight|Qt::AlignVCenter);
        formLayout->setFormAlignment(Qt::AlignHCenter|Qt::AlignTop);
        label = new QLabel(appearanceTab);
        label->setObjectName("label");

        formLayout->setWidget(0, QFormLayout::ItemRole::LabelRole, label);

        kcfg_TitleAlignment = new QComboBox(appearanceTab);
        kcfg_TitleAlignment->setObjectName("kcfg_TitleAlignment");

        formLayout->setWidget(0, QFormLayout::ItemRole::FieldRole, kcfg_TitleAlignment);

        label_2 = new QLabel(appearanceTab);
        label_2->setObjectName("label_2");

        formLayout->setWidget(1, QFormLayout::ItemRole::LabelRole, label_2);

        kcfg_ButtonSize = new QComboBox(appearanceTab);
        kcfg_ButtonSize->setObjectName("kcfg_ButtonSize");

        formLayout->setWidget(1, QFormLayout::ItemRole::FieldRole, kcfg_ButtonSize);

        label_3 = new QLabel(appearanceTab);
        label_3->setObjectName("label_3");

        formLayout->setWidget(2, QFormLayout::ItemRole::LabelRole, label_3);

        kcfg_ActiveOpacity = new QSpinBox(appearanceTab);
        kcfg_ActiveOpacity->setObjectName("kcfg_ActiveOpacity");
        kcfg_ActiveOpacity->setMinimum(10);
        kcfg_ActiveOpacity->setMaximum(100);

        formLayout->setWidget(2, QFormLayout::ItemRole::FieldRole, kcfg_ActiveOpacity);

        label_4 = new QLabel(appearanceTab);
        label_4->setObjectName("label_4");

        formLayout->setWidget(3, QFormLayout::ItemRole::LabelRole, label_4);

        kcfg_InactiveOpacity = new QSpinBox(appearanceTab);
        kcfg_InactiveOpacity->setObjectName("kcfg_InactiveOpacity");
        kcfg_InactiveOpacity->setMinimum(10);
        kcfg_InactiveOpacity->setMaximum(100);

        formLayout->setWidget(3, QFormLayout::ItemRole::FieldRole, kcfg_InactiveOpacity);

        label_10 = new QLabel(appearanceTab);
        label_10->setObjectName("label_10");

        formLayout->setWidget(4, QFormLayout::ItemRole::LabelRole, label_10);

        kcfg_CornerRadius = new QSpinBox(appearanceTab);
        kcfg_CornerRadius->setObjectName("kcfg_CornerRadius");
        kcfg_CornerRadius->setMinimum(0);
        kcfg_CornerRadius->setMaximum(16);

        formLayout->setWidget(4, QFormLayout::ItemRole::FieldRole, kcfg_CornerRadius);

        kcfg_BottomCorners = new QCheckBox(appearanceTab);
        kcfg_BottomCorners->setObjectName("kcfg_BottomCorners");
        kcfg_BottomCorners->setChecked(true);

        formLayout->setWidget(5, QFormLayout::ItemRole::FieldRole, kcfg_BottomCorners);

        kcfg_SquareCornersTiled = new QCheckBox(appearanceTab);
        kcfg_SquareCornersTiled->setObjectName("kcfg_SquareCornersTiled");
        kcfg_SquareCornersTiled->setChecked(false);

        formLayout->setWidget(6, QFormLayout::ItemRole::FieldRole, kcfg_SquareCornersTiled);

        kcfg_UseCustomBorderColors = new QCheckBox(appearanceTab);
        kcfg_UseCustomBorderColors->setObjectName("kcfg_UseCustomBorderColors");

        formLayout->setWidget(7, QFormLayout::ItemRole::FieldRole, kcfg_UseCustomBorderColors);

        kcfg_ActiveBorderColorIndentLayout = new QHBoxLayout();
        kcfg_ActiveBorderColorIndentLayout->setObjectName("kcfg_ActiveBorderColorIndentLayout");
        kcfg_ActiveBorderColorIndentSpacer = new QSpacerItem(20, 0, QSizePolicy::Policy::Fixed, QSizePolicy::Policy::Minimum);

        kcfg_ActiveBorderColorIndentLayout->addItem(kcfg_ActiveBorderColorIndentSpacer);

        kcfg_ActiveBorderColorFormLayout = new QFormLayout();
        kcfg_ActiveBorderColorFormLayout->setObjectName("kcfg_ActiveBorderColorFormLayout");
        kcfg_ActiveBorderColorFormLayout->setLabelAlignment(Qt::AlignRight|Qt::AlignVCenter);
        kcfg_ActiveBorderUsesAccent = new QCheckBox(appearanceTab);
        kcfg_ActiveBorderUsesAccent->setObjectName("kcfg_ActiveBorderUsesAccent");

        kcfg_ActiveBorderColorFormLayout->setWidget(0, QFormLayout::ItemRole::SpanningRole, kcfg_ActiveBorderUsesAccent);

        label_11 = new QLabel(appearanceTab);
        label_11->setObjectName("label_11");

        kcfg_ActiveBorderColorFormLayout->setWidget(1, QFormLayout::ItemRole::LabelRole, label_11);

        kcfg_ActiveBorderColor = new KColorButton(appearanceTab);
        kcfg_ActiveBorderColor->setObjectName("kcfg_ActiveBorderColor");
        kcfg_ActiveBorderColor->setAlphaChannelEnabled(false);

        kcfg_ActiveBorderColorFormLayout->setWidget(1, QFormLayout::ItemRole::FieldRole, kcfg_ActiveBorderColor);

        label_12 = new QLabel(appearanceTab);
        label_12->setObjectName("label_12");

        kcfg_ActiveBorderColorFormLayout->setWidget(2, QFormLayout::ItemRole::LabelRole, label_12);

        kcfg_InactiveBorderColor = new KColorButton(appearanceTab);
        kcfg_InactiveBorderColor->setObjectName("kcfg_InactiveBorderColor");
        kcfg_InactiveBorderColor->setAlphaChannelEnabled(false);

        kcfg_ActiveBorderColorFormLayout->setWidget(2, QFormLayout::ItemRole::FieldRole, kcfg_InactiveBorderColor);


        kcfg_ActiveBorderColorIndentLayout->addLayout(kcfg_ActiveBorderColorFormLayout);


        formLayout->setLayout(8, QFormLayout::ItemRole::FieldRole, kcfg_ActiveBorderColorIndentLayout);

        kcfg_OutlineActive = new QCheckBox(appearanceTab);
        kcfg_OutlineActive->setObjectName("kcfg_OutlineActive");

        formLayout->setWidget(10, QFormLayout::ItemRole::FieldRole, kcfg_OutlineActive);

        kcfg_HideCaptionWhenLimitedSpace = new QCheckBox(appearanceTab);
        kcfg_HideCaptionWhenLimitedSpace->setObjectName("kcfg_HideCaptionWhenLimitedSpace");

        formLayout->setWidget(12, QFormLayout::ItemRole::FieldRole, kcfg_HideCaptionWhenLimitedSpace);

        kcfg_MinWidthForCaptionIndentLayout = new QHBoxLayout();
        kcfg_MinWidthForCaptionIndentLayout->setObjectName("kcfg_MinWidthForCaptionIndentLayout");
        kcfg_MinWidthForCaptionIndentSpacer = new QSpacerItem(20, 0, QSizePolicy::Policy::Fixed, QSizePolicy::Policy::Minimum);

        kcfg_MinWidthForCaptionIndentLayout->addItem(kcfg_MinWidthForCaptionIndentSpacer);

        kcfg_MinWidthForCaptionFormLayout = new QFormLayout();
        kcfg_MinWidthForCaptionFormLayout->setObjectName("kcfg_MinWidthForCaptionFormLayout");
        kcfg_MinWidthForCaptionFormLayout->setLabelAlignment(Qt::AlignRight|Qt::AlignVCenter);
        label_minWidthForCaption = new QLabel(appearanceTab);
        label_minWidthForCaption->setObjectName("label_minWidthForCaption");

        kcfg_MinWidthForCaptionFormLayout->setWidget(0, QFormLayout::ItemRole::LabelRole, label_minWidthForCaption);

        kcfg_MinWidthForCaption = new QSpinBox(appearanceTab);
        kcfg_MinWidthForCaption->setObjectName("kcfg_MinWidthForCaption");
        kcfg_MinWidthForCaption->setMinimum(0);
        kcfg_MinWidthForCaption->setMaximum(500);

        kcfg_MinWidthForCaptionFormLayout->setWidget(0, QFormLayout::ItemRole::FieldRole, kcfg_MinWidthForCaption);


        kcfg_MinWidthForCaptionIndentLayout->addLayout(kcfg_MinWidthForCaptionFormLayout);


        formLayout->setLayout(13, QFormLayout::ItemRole::FieldRole, kcfg_MinWidthForCaptionIndentLayout);

        kcfg_ShowCaptionOnHover = new QCheckBox(appearanceTab);
        kcfg_ShowCaptionOnHover->setObjectName("kcfg_ShowCaptionOnHover");

        formLayout->setWidget(14, QFormLayout::ItemRole::FieldRole, kcfg_ShowCaptionOnHover);

        kcfg_AnimationsEnabled = new QCheckBox(appearanceTab);
        kcfg_AnimationsEnabled->setObjectName("kcfg_AnimationsEnabled");

        formLayout->setWidget(15, QFormLayout::ItemRole::FieldRole, kcfg_AnimationsEnabled);

        kcfg_AnimationsDurationIndentLayout = new QHBoxLayout();
        kcfg_AnimationsDurationIndentLayout->setObjectName("kcfg_AnimationsDurationIndentLayout");
        kcfg_AnimationsDurationIndentSpacer = new QSpacerItem(20, 0, QSizePolicy::Policy::Fixed, QSizePolicy::Policy::Minimum);

        kcfg_AnimationsDurationIndentLayout->addItem(kcfg_AnimationsDurationIndentSpacer);

        kcfg_AnimationsDurationFormLayout = new QFormLayout();
        kcfg_AnimationsDurationFormLayout->setObjectName("kcfg_AnimationsDurationFormLayout");
        kcfg_AnimationsDurationFormLayout->setLabelAlignment(Qt::AlignRight|Qt::AlignVCenter);
        label_9 = new QLabel(appearanceTab);
        label_9->setObjectName("label_9");

        kcfg_AnimationsDurationFormLayout->setWidget(0, QFormLayout::ItemRole::LabelRole, label_9);

        kcfg_AnimationsDuration = new QSpinBox(appearanceTab);
        kcfg_AnimationsDuration->setObjectName("kcfg_AnimationsDuration");
        kcfg_AnimationsDuration->setMinimum(0);
        kcfg_AnimationsDuration->setMaximum(1000);

        kcfg_AnimationsDurationFormLayout->setWidget(0, QFormLayout::ItemRole::FieldRole, kcfg_AnimationsDuration);


        kcfg_AnimationsDurationIndentLayout->addLayout(kcfg_AnimationsDurationFormLayout);


        formLayout->setLayout(16, QFormLayout::ItemRole::FieldRole, kcfg_AnimationsDurationIndentLayout);

        tabWidget->addTab(appearanceTab, QString());
        menuSearchTab = new QWidget();
        menuSearchTab->setObjectName("menuSearchTab");
        formLayout_2 = new QFormLayout(menuSearchTab);
        formLayout_2->setObjectName("formLayout_2");
        formLayout_2->setLabelAlignment(Qt::AlignRight|Qt::AlignVCenter);
        formLayout_2->setFormAlignment(Qt::AlignHCenter|Qt::AlignTop);
        kcfg_MenuAlwaysShow = new QCheckBox(menuSearchTab);
        kcfg_MenuAlwaysShow->setObjectName("kcfg_MenuAlwaysShow");

        formLayout_2->setWidget(0, QFormLayout::ItemRole::FieldRole, kcfg_MenuAlwaysShow);

        kcfg_SearchEnabled = new QCheckBox(menuSearchTab);
        kcfg_SearchEnabled->setObjectName("kcfg_SearchEnabled");

        formLayout_2->setWidget(1, QFormLayout::ItemRole::FieldRole, kcfg_SearchEnabled);

        kcfg_ShowDisabledActionsIndentLayout = new QHBoxLayout();
        kcfg_ShowDisabledActionsIndentLayout->setObjectName("kcfg_ShowDisabledActionsIndentLayout");
        kcfg_ShowDisabledActionsIndentSpacer = new QSpacerItem(20, 0, QSizePolicy::Policy::Fixed, QSizePolicy::Policy::Minimum);

        kcfg_ShowDisabledActionsIndentLayout->addItem(kcfg_ShowDisabledActionsIndentSpacer);

        kcfg_ShowDisabledActions = new QCheckBox(menuSearchTab);
        kcfg_ShowDisabledActions->setObjectName("kcfg_ShowDisabledActions");

        kcfg_ShowDisabledActionsIndentLayout->addWidget(kcfg_ShowDisabledActions);


        formLayout_2->setLayout(2, QFormLayout::ItemRole::FieldRole, kcfg_ShowDisabledActionsIndentLayout);

        kcfg_SearchIgnoreTopLevelIndentLayout = new QHBoxLayout();
        kcfg_SearchIgnoreTopLevelIndentLayout->setObjectName("kcfg_SearchIgnoreTopLevelIndentLayout");
        kcfg_SearchIgnoreTopLevelIndentSpacer = new QSpacerItem(20, 0, QSizePolicy::Policy::Fixed, QSizePolicy::Policy::Minimum);

        kcfg_SearchIgnoreTopLevelIndentLayout->addItem(kcfg_SearchIgnoreTopLevelIndentSpacer);

        kcfg_SearchIgnoreTopLevel = new QCheckBox(menuSearchTab);
        kcfg_SearchIgnoreTopLevel->setObjectName("kcfg_SearchIgnoreTopLevel");

        kcfg_SearchIgnoreTopLevelIndentLayout->addWidget(kcfg_SearchIgnoreTopLevel);


        formLayout_2->setLayout(3, QFormLayout::ItemRole::FieldRole, kcfg_SearchIgnoreTopLevelIndentLayout);

        kcfg_SearchIgnoreSubMenusIndentLayout = new QHBoxLayout();
        kcfg_SearchIgnoreSubMenusIndentLayout->setObjectName("kcfg_SearchIgnoreSubMenusIndentLayout");
        kcfg_SearchIgnoreSubMenusIndentSpacer = new QSpacerItem(40, 0, QSizePolicy::Policy::Fixed, QSizePolicy::Policy::Minimum);

        kcfg_SearchIgnoreSubMenusIndentLayout->addItem(kcfg_SearchIgnoreSubMenusIndentSpacer);

        kcfg_SearchIgnoreSubMenus = new QCheckBox(menuSearchTab);
        kcfg_SearchIgnoreSubMenus->setObjectName("kcfg_SearchIgnoreSubMenus");

        kcfg_SearchIgnoreSubMenusIndentLayout->addWidget(kcfg_SearchIgnoreSubMenus);


        formLayout_2->setLayout(4, QFormLayout::ItemRole::FieldRole, kcfg_SearchIgnoreSubMenusIndentLayout);

        kcfg_SearchFuzzyMatchingIndentLayout = new QHBoxLayout();
        kcfg_SearchFuzzyMatchingIndentLayout->setObjectName("kcfg_SearchFuzzyMatchingIndentLayout");
        kcfg_SearchFuzzyMatchingIndentSpacer = new QSpacerItem(20, 0, QSizePolicy::Policy::Fixed, QSizePolicy::Policy::Minimum);

        kcfg_SearchFuzzyMatchingIndentLayout->addItem(kcfg_SearchFuzzyMatchingIndentSpacer);

        kcfg_SearchFuzzyMatching = new QCheckBox(menuSearchTab);
        kcfg_SearchFuzzyMatching->setObjectName("kcfg_SearchFuzzyMatching");

        kcfg_SearchFuzzyMatchingIndentLayout->addWidget(kcfg_SearchFuzzyMatching);


        formLayout_2->setLayout(5, QFormLayout::ItemRole::FieldRole, kcfg_SearchFuzzyMatchingIndentLayout);

        kcfg_HamburgerMenu = new QCheckBox(menuSearchTab);
        kcfg_HamburgerMenu->setObjectName("kcfg_HamburgerMenu");

        formLayout_2->setWidget(6, QFormLayout::ItemRole::FieldRole, kcfg_HamburgerMenu);

        label_5 = new QLabel(menuSearchTab);
        label_5->setObjectName("label_5");

        formLayout_2->setWidget(7, QFormLayout::ItemRole::LabelRole, label_5);

        kcfg_MenuButtonHorzPadding = new QSpinBox(menuSearchTab);
        kcfg_MenuButtonHorzPadding->setObjectName("kcfg_MenuButtonHorzPadding");

        formLayout_2->setWidget(7, QFormLayout::ItemRole::FieldRole, kcfg_MenuButtonHorzPadding);

        kcfg_UseSystemMenuFont = new QCheckBox(menuSearchTab);
        kcfg_UseSystemMenuFont->setObjectName("kcfg_UseSystemMenuFont");

        formLayout_2->setWidget(9, QFormLayout::ItemRole::FieldRole, kcfg_UseSystemMenuFont);

        kcfg_UseSystemColors = new QCheckBox(menuSearchTab);
        kcfg_UseSystemColors->setObjectName("kcfg_UseSystemColors");

        formLayout_2->setWidget(10, QFormLayout::ItemRole::FieldRole, kcfg_UseSystemColors);

        kcfg_MenusFollowDecorationColors = new QCheckBox(menuSearchTab);
        kcfg_MenusFollowDecorationColors->setObjectName("kcfg_MenusFollowDecorationColors");

        formLayout_2->setWidget(11, QFormLayout::ItemRole::FieldRole, kcfg_MenusFollowDecorationColors);

        tabWidget->addTab(menuSearchTab, QString());
        shadowsTab = new QWidget();
        shadowsTab->setObjectName("shadowsTab");
        formLayout_3 = new QFormLayout(shadowsTab);
        formLayout_3->setObjectName("formLayout_3");
        formLayout_3->setLabelAlignment(Qt::AlignRight|Qt::AlignVCenter);
        formLayout_3->setFormAlignment(Qt::AlignHCenter|Qt::AlignTop);
        label_6 = new QLabel(shadowsTab);
        label_6->setObjectName("label_6");

        formLayout_3->setWidget(0, QFormLayout::ItemRole::LabelRole, label_6);

        kcfg_ShadowSize = new QComboBox(shadowsTab);
        kcfg_ShadowSize->setObjectName("kcfg_ShadowSize");

        formLayout_3->setWidget(0, QFormLayout::ItemRole::FieldRole, kcfg_ShadowSize);

        label_7 = new QLabel(shadowsTab);
        label_7->setObjectName("label_7");

        formLayout_3->setWidget(1, QFormLayout::ItemRole::LabelRole, label_7);

        kcfg_ShadowColor = new KColorButton(shadowsTab);
        kcfg_ShadowColor->setObjectName("kcfg_ShadowColor");

        formLayout_3->setWidget(1, QFormLayout::ItemRole::FieldRole, kcfg_ShadowColor);

        label_8 = new QLabel(shadowsTab);
        label_8->setObjectName("label_8");

        formLayout_3->setWidget(2, QFormLayout::ItemRole::LabelRole, label_8);

        horizontalLayout = new QHBoxLayout();
        horizontalLayout->setObjectName("horizontalLayout");
        kcfg_ShadowStrength = new QSlider(shadowsTab);
        kcfg_ShadowStrength->setObjectName("kcfg_ShadowStrength");
        kcfg_ShadowStrength->setMaximum(255);
        kcfg_ShadowStrength->setOrientation(Qt::Orientation::Horizontal);

        horizontalLayout->addWidget(kcfg_ShadowStrength);

        spinShadowStrength = new QSpinBox(shadowsTab);
        spinShadowStrength->setObjectName("spinShadowStrength");
        spinShadowStrength->setMaximum(255);

        horizontalLayout->addWidget(spinShadowStrength);


        formLayout_3->setLayout(2, QFormLayout::ItemRole::FieldRole, horizontalLayout);

        tabWidget->addTab(shadowsTab, QString());
        otherTab = new QWidget();
        otherTab->setObjectName("otherTab");
        formLayout_5 = new QFormLayout(otherTab);
        formLayout_5->setObjectName("formLayout_5");
        formLayout_5->setLabelAlignment(Qt::AlignRight|Qt::AlignVCenter);
        formLayout_5->setFormAlignment(Qt::AlignHCenter|Qt::AlignTop);
        horizontalLayout_2 = new QHBoxLayout();
        horizontalLayout_2->setObjectName("horizontalLayout_2");
        kcfg_LongPressEnabled = new QCheckBox(otherTab);
        kcfg_LongPressEnabled->setObjectName("kcfg_LongPressEnabled");

        horizontalLayout_2->addWidget(kcfg_LongPressEnabled);

        longPressInfoButton = new QToolButton(otherTab);
        longPressInfoButton->setObjectName("longPressInfoButton");

        horizontalLayout_2->addWidget(longPressInfoButton);

        horizontalSpacer_2 = new QSpacerItem(40, 20, QSizePolicy::Policy::Expanding, QSizePolicy::Policy::Minimum);

        horizontalLayout_2->addItem(horizontalSpacer_2);


        formLayout_5->setLayout(0, QFormLayout::ItemRole::FieldRole, horizontalLayout_2);

        kcfg_LongPressDurationIndentLayout = new QHBoxLayout();
        kcfg_LongPressDurationIndentLayout->setObjectName("kcfg_LongPressDurationIndentLayout");
        kcfg_LongPressDurationIndentSpacer = new QSpacerItem(20, 0, QSizePolicy::Policy::Fixed, QSizePolicy::Policy::Minimum);

        kcfg_LongPressDurationIndentLayout->addItem(kcfg_LongPressDurationIndentSpacer);

        kcfg_LongPressDurationFormLayout = new QFormLayout();
        kcfg_LongPressDurationFormLayout->setObjectName("kcfg_LongPressDurationFormLayout");
        kcfg_LongPressDurationFormLayout->setLabelAlignment(Qt::AlignRight|Qt::AlignVCenter);
        label_13 = new QLabel(otherTab);
        label_13->setObjectName("label_13");

        kcfg_LongPressDurationFormLayout->setWidget(0, QFormLayout::ItemRole::LabelRole, label_13);

        kcfg_LongPressDuration = new QSpinBox(otherTab);
        kcfg_LongPressDuration->setObjectName("kcfg_LongPressDuration");
        kcfg_LongPressDuration->setMinimum(500);
        kcfg_LongPressDuration->setMaximum(5000);

        kcfg_LongPressDurationFormLayout->setWidget(0, QFormLayout::ItemRole::FieldRole, kcfg_LongPressDuration);


        kcfg_LongPressDurationIndentLayout->addLayout(kcfg_LongPressDurationFormLayout);


        formLayout_5->setLayout(1, QFormLayout::ItemRole::FieldRole, kcfg_LongPressDurationIndentLayout);

        kcfg_TilingPopupHoverEnabled = new QCheckBox(otherTab);
        kcfg_TilingPopupHoverEnabled->setObjectName("kcfg_TilingPopupHoverEnabled");

        formLayout_5->setWidget(3, QFormLayout::ItemRole::FieldRole, kcfg_TilingPopupHoverEnabled);

        kcfg_TilingPopupHoverDelayIndentLayout = new QHBoxLayout();
        kcfg_TilingPopupHoverDelayIndentLayout->setObjectName("kcfg_TilingPopupHoverDelayIndentLayout");
        kcfg_TilingPopupHoverDelayIndentSpacer = new QSpacerItem(20, 0, QSizePolicy::Policy::Fixed, QSizePolicy::Policy::Minimum);

        kcfg_TilingPopupHoverDelayIndentLayout->addItem(kcfg_TilingPopupHoverDelayIndentSpacer);

        kcfg_TilingPopupHoverDelayFormLayout = new QFormLayout();
        kcfg_TilingPopupHoverDelayFormLayout->setObjectName("kcfg_TilingPopupHoverDelayFormLayout");
        kcfg_TilingPopupHoverDelayFormLayout->setLabelAlignment(Qt::AlignRight|Qt::AlignVCenter);
        tilingPopupHoverDelayLabel = new QLabel(otherTab);
        tilingPopupHoverDelayLabel->setObjectName("tilingPopupHoverDelayLabel");

        kcfg_TilingPopupHoverDelayFormLayout->setWidget(0, QFormLayout::ItemRole::LabelRole, tilingPopupHoverDelayLabel);

        kcfg_TilingPopupHoverDelay = new QSpinBox(otherTab);
        kcfg_TilingPopupHoverDelay->setObjectName("kcfg_TilingPopupHoverDelay");
        kcfg_TilingPopupHoverDelay->setMinimum(500);
        kcfg_TilingPopupHoverDelay->setMaximum(5000);

        kcfg_TilingPopupHoverDelayFormLayout->setWidget(0, QFormLayout::ItemRole::FieldRole, kcfg_TilingPopupHoverDelay);


        kcfg_TilingPopupHoverDelayIndentLayout->addLayout(kcfg_TilingPopupHoverDelayFormLayout);


        formLayout_5->setLayout(4, QFormLayout::ItemRole::FieldRole, kcfg_TilingPopupHoverDelayIndentLayout);

        kcfg_DragFromButtonsEnabled = new QCheckBox(otherTab);
        kcfg_DragFromButtonsEnabled->setObjectName("kcfg_DragFromButtonsEnabled");

        formLayout_5->setWidget(2, QFormLayout::ItemRole::FieldRole, kcfg_DragFromButtonsEnabled);

        tabWidget->addTab(otherTab, QString());
        windowManagementTab = new QWidget();
        windowManagementTab->setObjectName("windowManagementTab");
        windowManagementLayout = new QFormLayout(windowManagementTab);
        windowManagementLayout->setObjectName("windowManagementLayout");
        windowManagementLayout->setLabelAlignment(Qt::AlignRight|Qt::AlignVCenter);
        windowManagementLayout->setFormAlignment(Qt::AlignHCenter|Qt::AlignTop);
        kcfg_RememberWindowState = new QCheckBox(windowManagementTab);
        kcfg_RememberWindowState->setObjectName("kcfg_RememberWindowState");

        windowManagementLayout->setWidget(0, QFormLayout::ItemRole::FieldRole, kcfg_RememberWindowState);

        windowRestorationOptions = new QWidget(windowManagementTab);
        windowRestorationOptions->setObjectName("windowRestorationOptions");
        windowRestorationOptionsLayout = new QVBoxLayout(windowRestorationOptions);
        windowRestorationOptionsLayout->setObjectName("windowRestorationOptionsLayout");
        windowRestorationOptionsLayout->setContentsMargins(20, 0, 0, 0);
        kcfg_RememberWindowScreen = new QCheckBox(windowRestorationOptions);
        kcfg_RememberWindowScreen->setObjectName("kcfg_RememberWindowScreen");

        windowRestorationOptionsLayout->addWidget(kcfg_RememberWindowScreen);

        kcfg_RememberWindowDesktop = new QCheckBox(windowRestorationOptions);
        kcfg_RememberWindowDesktop->setObjectName("kcfg_RememberWindowDesktop");

        windowRestorationOptionsLayout->addWidget(kcfg_RememberWindowDesktop);

        kcfg_UseKWinPlacementForAdditionalWindows = new QCheckBox(windowRestorationOptions);
        kcfg_UseKWinPlacementForAdditionalWindows->setObjectName("kcfg_UseKWinPlacementForAdditionalWindows");

        windowRestorationOptionsLayout->addWidget(kcfg_UseKWinPlacementForAdditionalWindows);

        kcfg_RestoreWindowTiling = new QCheckBox(windowRestorationOptions);
        kcfg_RestoreWindowTiling->setObjectName("kcfg_RestoreWindowTiling");

        windowRestorationOptionsLayout->addWidget(kcfg_RestoreWindowTiling);

        kcfg_ResizeOtherTiledWindows = new QCheckBox(windowRestorationOptions);
        kcfg_ResizeOtherTiledWindows->setObjectName("kcfg_ResizeOtherTiledWindows");

        windowRestorationOptionsLayout->addWidget(kcfg_ResizeOtherTiledWindows);


        windowManagementLayout->setWidget(1, QFormLayout::ItemRole::FieldRole, windowRestorationOptions);

        windowManagementConflictLabel = new QLabel(windowManagementTab);
        windowManagementConflictLabel->setObjectName("windowManagementConflictLabel");
        windowManagementConflictLabel->setWordWrap(true);
        windowManagementConflictLabel->setVisible(false);

        windowManagementLayout->setWidget(2, QFormLayout::ItemRole::FieldRole, windowManagementConflictLabel);

        tabWidget->addTab(windowManagementTab, QString());
        exceptionsTab = new QWidget();
        exceptionsTab->setObjectName("exceptionsTab");
        verticalLayout_exceptions = new QVBoxLayout(exceptionsTab);
        verticalLayout_exceptions->setObjectName("verticalLayout_exceptions");
        exceptionsWidget = new Material::ExceptionListWidget(exceptionsTab);
        exceptionsWidget->setObjectName("exceptionsWidget");

        verticalLayout_exceptions->addWidget(exceptionsWidget);

        tabWidget->addTab(exceptionsTab, QString());

        verticalLayout->addWidget(tabWidget);

        verticalSpacer = new QSpacerItem(20, 40, QSizePolicy::Policy::Minimum, QSizePolicy::Policy::Expanding);

        verticalLayout->addItem(verticalSpacer);


        retranslateUi(Config);

        tabWidget->setCurrentIndex(0);


        QMetaObject::connectSlotsByName(Config);
    } // setupUi

    void retranslateUi(QWidget *Config)
    {
        Config->setWindowTitle(tr2i18n("Form", nullptr));
        label->setText(tr2i18n("Title alignment", nullptr));
#if QT_CONFIG(tooltip)
        label->setToolTip(tr2i18n("Center aligns the title within the available space.\n"
"Center (Full Width) centers it on the window,\n"
"shifting it to avoid menus and buttons.", nullptr));
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        kcfg_TitleAlignment->setToolTip(tr2i18n("Center aligns the title within the available space.\n"
"Center (Full Width) centers it on the window,\n"
"shifting it to avoid menus and buttons.", nullptr));
#endif // QT_CONFIG(tooltip)
        label_2->setText(tr2i18n("Button size", nullptr));
        label_3->setText(tr2i18n("Active window opacity", nullptr));
#if QT_CONFIG(tooltip)
        label_3->setToolTip(tr2i18n("Adjusts the opacity of the active window title bar and borders.\n"
"Does not change the opacity of the window contents.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_ActiveOpacity->setSuffix(tr2i18n("%", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_ActiveOpacity->setToolTip(tr2i18n("Adjusts the opacity of the active window title bar and borders.\n"
"Does not change the opacity of the window contents.", nullptr));
#endif // QT_CONFIG(tooltip)
        label_4->setText(tr2i18n("Inactive window opacity", nullptr));
#if QT_CONFIG(tooltip)
        label_4->setToolTip(tr2i18n("Adjusts the opacity of inactive window title bars and borders.\n"
"Does not change the opacity of the window contents.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_InactiveOpacity->setSuffix(tr2i18n("%", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_InactiveOpacity->setToolTip(tr2i18n("Adjusts the opacity of inactive window title bars and borders.\n"
"Does not change the opacity of the window contents.", nullptr));
#endif // QT_CONFIG(tooltip)
        label_10->setText(tr2i18n("Corner radius", nullptr));
        kcfg_CornerRadius->setSuffix(tr2i18n("px", nullptr));
        kcfg_BottomCorners->setText(tr2i18n("Round bottom corners", nullptr));
        kcfg_SquareCornersTiled->setText(tr2i18n("Don't round corners for tiled windows", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_SquareCornersTiled->setToolTip(tr2i18n("Uses square corners when a window is snapped to a tiling zone.\n"
"Floating windows keep the configured corner rounding.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_UseCustomBorderColors->setText(tr2i18n("Use custom border and outline colors", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_UseCustomBorderColors->setToolTip(tr2i18n("Uses the selected colors for borders and the outline, if enabled.\n"
"When disabled, uses the frame color from the window color scheme.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_ActiveBorderUsesAccent->setText(tr2i18n("Use accent color for the active window border", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_ActiveBorderUsesAccent->setToolTip(tr2i18n("Uses the window color scheme accent color instead\n"
"of the manually selected active border color.\n"
"Also applies to the outline.", nullptr));
#endif // QT_CONFIG(tooltip)
        label_11->setText(tr2i18n("Active window border color", nullptr));
        label_12->setText(tr2i18n("Inactive window border color", nullptr));
        kcfg_OutlineActive->setText(tr2i18n("Paint a thin outline around the window", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_OutlineActive->setToolTip(tr2i18n("Draws a thin line around the window\n"
"using the active or inactive border color.\n"
"The outline stays opaque even when the decoration is transparent.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_HideCaptionWhenLimitedSpace->setText(tr2i18n("Hide window title when space is limited", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_HideCaptionWhenLimitedSpace->setToolTip(tr2i18n("Hides the title when the application menu\n"
"leaves less space than the configured minimum.\n"
"When disabled, keeps the title visible and shortens it as needed.", nullptr));
#endif // QT_CONFIG(tooltip)
        label_minWidthForCaption->setText(tr2i18n("Minimum reserved space", nullptr));
#if QT_CONFIG(tooltip)
        label_minWidthForCaption->setToolTip(tr2i18n("Minimum width in pixels available beside the\n"
"application menu before the title is hidden.\n"
"Only applies when hiding the title for limited space is enabled.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_MinWidthForCaption->setSuffix(tr2i18n(" px", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_MinWidthForCaption->setToolTip(tr2i18n("Minimum width in pixels available beside the\n"
"application menu before the title is hidden.\n"
"Only applies when hiding the title for limited space is enabled.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_ShowCaptionOnHover->setText(tr2i18n("Show window title on mouse over", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_ShowCaptionOnHover->setToolTip(tr2i18n("Show the window title on mouse over when it is\n"
"hidden due to limited space or shortened to fit.\n"
"Requires the application menu to be always visible.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_AnimationsEnabled->setText(tr2i18n("Enable animations", nullptr));
        label_9->setText(tr2i18n("Animation duration", nullptr));
        kcfg_AnimationsDuration->setSuffix(tr2i18n("ms", nullptr));
        tabWidget->setTabText(tabWidget->indexOf(appearanceTab), tr2i18n("Appearance", nullptr));
        kcfg_MenuAlwaysShow->setText(tr2i18n("Always show application menu", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_MenuAlwaysShow->setToolTip(tr2i18n("Keeps the application menu visible in the title bar.\n"
"When disabled, the menu appears on mouse over.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_SearchEnabled->setText(tr2i18n("Enable search button", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_SearchEnabled->setToolTip(tr2i18n("Adds a button to find and run application menu commands.\n"
"Requires the application to export its menu to the decoration.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_ShowDisabledActions->setText(tr2i18n("Show disabled menu actions", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_ShowDisabledActions->setToolTip(tr2i18n("Includes unavailable commands in search results.\n"
"They remain disabled and cannot be run.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_SearchIgnoreTopLevel->setText(tr2i18n("Ignore top-level menu labels", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_SearchIgnoreTopLevel->setToolTip(tr2i18n("Excludes top-level menu names, such as File or Edit, from matching.\n"
"Commands inside those menus are still searched.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_SearchIgnoreSubMenus->setText(tr2i18n("Also ignore submenu labels", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_SearchIgnoreSubMenus->setToolTip(tr2i18n("Searches command names only, excluding the names of their parent menus.\n"
"Also enables ignoring top-level menu labels.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_SearchFuzzyMatching->setText(tr2i18n("Enable fuzzy search", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_SearchFuzzyMatching->setToolTip(tr2i18n("Finds approximate matches, including minor typing errors, and ranks results by relevance.\n"
"When disabled, searches for the typed text as a substring.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_HamburgerMenu->setText(tr2i18n("Use hamburger menu", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_HamburgerMenu->setToolTip(tr2i18n("Collects the application menu in one button instead of\n"
"showing separate top-level menu buttons in the title bar.", nullptr));
#endif // QT_CONFIG(tooltip)
        label_5->setText(tr2i18n("Menu item spacing", nullptr));
#if QT_CONFIG(tooltip)
        label_5->setToolTip(tr2i18n("Adds horizontal space on both sides of\n"
"menu labels in the title bar.\n"
"Higher values make the buttons wider.", nullptr));
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        kcfg_MenuButtonHorzPadding->setToolTip(tr2i18n("Adds horizontal space on both sides of\n"
"menu labels in the title bar.\n"
"Higher values make the buttons wider.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_UseSystemMenuFont->setText(tr2i18n("Use system menu font", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_UseSystemMenuFont->setToolTip(tr2i18n("Uses the system menu font.\n"
"When disabled, uses the title bar font.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_UseSystemColors->setText(tr2i18n("Use system colors", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_UseSystemColors->setToolTip(tr2i18n("Uses system selection colors to highlight application menu buttons.\n"
"When disabled, uses the decoration button highlighting.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_MenusFollowDecorationColors->setText(tr2i18n("Menus follow decoration colors", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_MenusFollowDecorationColors->setToolTip(tr2i18n("Uses the window color scheme for popup menus and the tiling popup.\n"
"When disabled, uses the default system palette.", nullptr));
#endif // QT_CONFIG(tooltip)
        tabWidget->setTabText(tabWidget->indexOf(menuSearchTab), tr2i18n("Menu and Search", nullptr));
        label_6->setText(tr2i18n("Shadow size", nullptr));
        label_7->setText(tr2i18n("Shadow color", nullptr));
        label_8->setText(tr2i18n("Shadow strength", nullptr));
#if QT_CONFIG(tooltip)
        label_8->setToolTip(tr2i18n("Adjusts shadow opacity without changing its size.\n"
"Higher values make the shadow stronger.", nullptr));
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        kcfg_ShadowStrength->setToolTip(tr2i18n("Adjusts shadow opacity without changing its size.\n"
"Higher values make the shadow stronger.", nullptr));
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        spinShadowStrength->setToolTip(tr2i18n("Adjusts shadow opacity without changing its size.\n"
"Higher values make the shadow stronger.", nullptr));
#endif // QT_CONFIG(tooltip)
        tabWidget->setTabText(tabWidget->indexOf(shadowsTab), tr2i18n("Shadows", nullptr));
        kcfg_LongPressEnabled->setText(tr2i18n("Enable long-press actions on window buttons", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_LongPressEnabled->setToolTip(tr2i18n("Hold Maximize to show snapping zones, Minimize to minimize other windows\n"
"on the screen, or Close to minimize to the system tray.\n"
"Requires the corresponding support or scripts.\n"
"See the information button for requirements.", nullptr));
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        longPressInfoButton->setToolTip(tr2i18n("<html><body><div style=\"width: 350px;\">\n"
"<p>When enabled:</p>\n"
"<ul>\n"
"<li>Long-pressing the close button minimizes the window to the system tray (requires the kwin-minimize2tray plugin)</li>\n"
"<li>Long-pressing the minimize button minimizes all windows except the current one (requires Plasma 6.6 or later)</li>\n"
"</ul>\n"
"</div></body></html>", nullptr));
#endif // QT_CONFIG(tooltip)
        longPressInfoButton->setText(QString());
        label_13->setText(tr2i18n("Long-press duration", nullptr));
#if QT_CONFIG(tooltip)
        label_13->setToolTip(tr2i18n("Time to hold a window button before its additional action is triggered.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_LongPressDuration->setSuffix(tr2i18n(" ms", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_LongPressDuration->setToolTip(tr2i18n("Time to hold a window button before its additional action is triggered.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_TilingPopupHoverEnabled->setText(tr2i18n("Open tiling popup when hovering over maximize", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_TilingPopupHoverEnabled->setToolTip(tr2i18n("Shows snapping zones when the pointer stays over Maximize, without clicking.\n"
"Requires the Unity Ambiance Tiling Popup KWin script.", nullptr));
#endif // QT_CONFIG(tooltip)
        tilingPopupHoverDelayLabel->setText(tr2i18n("Tiling popup hover delay", nullptr));
#if QT_CONFIG(tooltip)
        tilingPopupHoverDelayLabel->setToolTip(tr2i18n("Time to wait before opening the tiling\n"
"popup while the pointer stays over Maximize.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_TilingPopupHoverDelay->setSuffix(tr2i18n(" ms", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_TilingPopupHoverDelay->setToolTip(tr2i18n("Time to wait before opening the tiling\n"
"popup while the pointer stays over Maximize.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_DragFromButtonsEnabled->setText(tr2i18n("Allow window dragging from buttons", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_DragFromButtonsEnabled->setToolTip(tr2i18n("Allows window dragging to start from decoration\n"
"buttons such as Minimize and Maximize.\n"
"Application menu buttons still allow dragging when this is disabled.", nullptr));
#endif // QT_CONFIG(tooltip)
        tabWidget->setTabText(tabWidget->indexOf(otherTab), tr2i18n("Button Options", nullptr));
        kcfg_RememberWindowState->setText(tr2i18n("Remember window position (Wayland)", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_RememberWindowState->setToolTip(tr2i18n("Save window position when a window closes\n"
"and restore it when it opens again.\n"
"The application controls its size.\n"
"Requires the Unity Ambiance Tiling Popup KWin script.\n"
"Windows of the same application without a distinct identity\n"
"share the state of the last closed window.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_RememberWindowScreen->setText(tr2i18n("Remember the screen where the window was last closed", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_RememberWindowScreen->setToolTip(tr2i18n("Restore the saved screen.\n"
"When disabled, use the screen chosen by KWin when the window opens.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_RememberWindowDesktop->setText(tr2i18n("Remember the virtual desktop where the window was last closed", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_RememberWindowDesktop->setToolTip(tr2i18n("Restore the saved virtual desktop, switch to it and activate the window.\n"
"When disabled, keep the desktop chosen when the window opens.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_UseKWinPlacementForAdditionalWindows->setText(tr2i18n("Let KWin place additional windows of the same application", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_UseKWinPlacementForAdditionalWindows->setToolTip(tr2i18n("When another normal window of the same application is already\n"
"open, leave position, screen, virtual desktop and tiling to KWin.\n"
"The first window still uses saved restoration.\n"
"When disabled, apply the restoration settings to\n"
"additional windows too, cascading overlapping windows.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_RestoreWindowTiling->setText(tr2i18n("Restore snapped window state", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_RestoreWindowTiling->setToolTip(tr2i18n("Restore saved edge snapping or custom tiling when a window reopens.\n"
"When disabled, reopen it floating with its known normal size.", nullptr));
#endif // QT_CONFIG(tooltip)
        kcfg_ResizeOtherTiledWindows->setText(tr2i18n("Resize other snapped windows when restoring saved proportions", nullptr));
#if QT_CONFIG(tooltip)
        kcfg_ResizeOtherTiledWindows->setToolTip(tr2i18n("Allow restoring a snapped window's saved proportions to\n"
"resize other windows in the same quick-tile layout.\n"
"When disabled, restore the saved proportions only to the reopened window.", nullptr));
#endif // QT_CONFIG(tooltip)
        windowManagementConflictLabel->setText(tr2i18n("Window management is disabled while Remember Window Positions is enabled in KWin Scripts.", nullptr));
        tabWidget->setTabText(tabWidget->indexOf(windowManagementTab), tr2i18n("Window Management", nullptr));
        tabWidget->setTabText(tabWidget->indexOf(exceptionsTab), tr2i18n("Window-Specific Overrides", nullptr));
    } // retranslateUi

};

namespace Ui {
    class Config: public Ui_Config {};
} // namespace Ui

QT_END_NAMESPACE

#endif // CONFIG_H

