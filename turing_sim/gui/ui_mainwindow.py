# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'main_window.ui'
##
## Created by: Qt User Interface Compiler version 6.12.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QAction, QBrush, QColor, QConicalGradient,
    QCursor, QFont, QFontDatabase, QGradient,
    QIcon, QImage, QKeySequence, QLinearGradient,
    QPainter, QPalette, QPixmap, QRadialGradient,
    QTransform)
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QComboBox, QFrame,
    QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QMainWindow, QMenu, QMenuBar, QPushButton,
    QSizePolicy, QSlider, QSpacerItem, QStatusBar,
    QTabWidget, QTableWidget, QTableWidgetItem, QVBoxLayout,
    QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1160, 830)
        MainWindow.setMinimumSize(QSize(960, 680))
        self.actionImportJson = QAction(MainWindow)
        self.actionImportJson.setObjectName(u"actionImportJson")
        self.actionExportJson = QAction(MainWindow)
        self.actionExportJson.setObjectName(u"actionExportJson")
        self.actionExit = QAction(MainWindow)
        self.actionExit.setObjectName(u"actionExit")
        self.actionStep = QAction(MainWindow)
        self.actionStep.setObjectName(u"actionStep")
        self.actionPlayPause = QAction(MainWindow)
        self.actionPlayPause.setObjectName(u"actionPlayPause")
        self.actionRunAll = QAction(MainWindow)
        self.actionRunAll.setObjectName(u"actionRunAll")
        self.actionReset = QAction(MainWindow)
        self.actionReset.setObjectName(u"actionReset")
        self.actionSaveBookmark = QAction(MainWindow)
        self.actionSaveBookmark.setObjectName(u"actionSaveBookmark")
        self.actionDeleteLastBookmark = QAction(MainWindow)
        self.actionDeleteLastBookmark.setObjectName(u"actionDeleteLastBookmark")
        self.actionRefreshDb = QAction(MainWindow)
        self.actionRefreshDb.setObjectName(u"actionRefreshDb")
        self.actionHelp = QAction(MainWindow)
        self.actionHelp.setObjectName(u"actionHelp")
        self.actionAbout = QAction(MainWindow)
        self.actionAbout.setObjectName(u"actionAbout")
        self.centralWidget = QWidget(MainWindow)
        self.centralWidget.setObjectName(u"centralWidget")
        self.rootLayout = QVBoxLayout(self.centralWidget)
        self.rootLayout.setSpacing(0)
        self.rootLayout.setObjectName(u"rootLayout")
        self.rootLayout.setContentsMargins(0, 0, 0, 0)
        self.headerBanner = QFrame(self.centralWidget)
        self.headerBanner.setObjectName(u"headerBanner")
        self.bannerLayout = QHBoxLayout(self.headerBanner)
        self.bannerLayout.setSpacing(12)
        self.bannerLayout.setObjectName(u"bannerLayout")
        self.bannerLayout.setContentsMargins(20, 12, 20, 12)
        self.brandMark = QLabel(self.headerBanner)
        self.brandMark.setObjectName(u"brandMark")
        self.brandMark.setMinimumSize(QSize(38, 38))
        self.brandMark.setMaximumSize(QSize(38, 38))
        self.brandMark.setAlignment(Qt.AlignCenter)

        self.bannerLayout.addWidget(self.brandMark)

        self.titleTextLayout = QVBoxLayout()
        self.titleTextLayout.setSpacing(1)
        self.titleTextLayout.setObjectName(u"titleTextLayout")
        self.appTitle = QLabel(self.headerBanner)
        self.appTitle.setObjectName(u"appTitle")

        self.titleTextLayout.addWidget(self.appTitle)


        self.bannerLayout.addLayout(self.titleTextLayout)

        self.bannerSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.bannerLayout.addItem(self.bannerSpacer)

        self.dbStatusLabel = QLabel(self.headerBanner)
        self.dbStatusLabel.setObjectName(u"dbStatusLabel")
        self.dbStatusLabel.setProperty(u"muted", True)

        self.bannerLayout.addWidget(self.dbStatusLabel)


        self.rootLayout.addWidget(self.headerBanner)

        self.bodyContainer = QWidget(self.centralWidget)
        self.bodyContainer.setObjectName(u"bodyContainer")
        self.bodyLayout = QVBoxLayout(self.bodyContainer)
        self.bodyLayout.setObjectName(u"bodyLayout")
        self.bodyLayout.setContentsMargins(16, 10, 16, 12)
        self.tabs = QTabWidget(self.bodyContainer)
        self.tabs.setObjectName(u"tabs")
        self.tabSimulator = QWidget()
        self.tabSimulator.setObjectName(u"tabSimulator")
        self.simRootLayout = QVBoxLayout(self.tabSimulator)
        self.simRootLayout.setSpacing(12)
        self.simRootLayout.setObjectName(u"simRootLayout")
        self.simRootLayout.setContentsMargins(0, 4, 0, 0)
        self.topCard = QFrame(self.tabSimulator)
        self.topCard.setObjectName(u"topCard")
        self.topCard.setProperty(u"card", True)
        self.topCardLayout = QVBoxLayout(self.topCard)
        self.topCardLayout.setSpacing(10)
        self.topCardLayout.setObjectName(u"topCardLayout")
        self.topCardLayout.setContentsMargins(16, 14, 16, 14)
        self.presetRowLayout = QHBoxLayout()
        self.presetRowLayout.setSpacing(10)
        self.presetRowLayout.setObjectName(u"presetRowLayout")
        self.lblAlgo = QLabel(self.topCard)
        self.lblAlgo.setObjectName(u"lblAlgo")
        self.lblAlgo.setProperty(u"muted", True)

        self.presetRowLayout.addWidget(self.lblAlgo)

        self.presetCombo = QComboBox(self.topCard)
        self.presetCombo.setObjectName(u"presetCombo")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(2)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.presetCombo.sizePolicy().hasHeightForWidth())
        self.presetCombo.setSizePolicy(sizePolicy)

        self.presetRowLayout.addWidget(self.presetCombo)

        self.algoInfoBtn = QPushButton(self.topCard)
        self.algoInfoBtn.setObjectName(u"algoInfoBtn")
        self.algoInfoBtn.setMinimumSize(QSize(32, 32))
        self.algoInfoBtn.setMaximumSize(QSize(32, 32))

        self.presetRowLayout.addWidget(self.algoInfoBtn)

        self.lblInput = QLabel(self.topCard)
        self.lblInput.setObjectName(u"lblInput")
        self.lblInput.setProperty(u"muted", True)

        self.presetRowLayout.addWidget(self.lblInput)

        self.inputEdit = QLineEdit(self.topCard)
        self.inputEdit.setObjectName(u"inputEdit")
        sizePolicy.setHeightForWidth(self.inputEdit.sizePolicy().hasHeightForWidth())
        self.inputEdit.setSizePolicy(sizePolicy)

        self.presetRowLayout.addWidget(self.inputEdit)

        self.sampleCombo = QComboBox(self.topCard)
        self.sampleCombo.setObjectName(u"sampleCombo")
        self.sampleCombo.setMinimumSize(QSize(130, 0))

        self.presetRowLayout.addWidget(self.sampleCombo)

        self.loadBtn = QPushButton(self.topCard)
        self.loadBtn.setObjectName(u"loadBtn")

        self.presetRowLayout.addWidget(self.loadBtn)


        self.topCardLayout.addLayout(self.presetRowLayout)


        self.simRootLayout.addWidget(self.topCard)

        self.tapeCard = QFrame(self.tabSimulator)
        self.tapeCard.setObjectName(u"tapeCard")
        self.tapeCard.setProperty(u"card", True)
        self.tapeCardLayout = QVBoxLayout(self.tapeCard)
        self.tapeCardLayout.setSpacing(10)
        self.tapeCardLayout.setObjectName(u"tapeCardLayout")
        self.tapeCardLayout.setContentsMargins(16, 12, 16, 14)
        self.tapeHeaderRow = QHBoxLayout()
        self.tapeHeaderRow.setSpacing(8)
        self.tapeHeaderRow.setObjectName(u"tapeHeaderRow")
        self.tapeTitle = QLabel(self.tapeCard)
        self.tapeTitle.setObjectName(u"tapeTitle")
        self.tapeTitle.setProperty(u"sectionTitle", True)

        self.tapeHeaderRow.addWidget(self.tapeTitle)

        self.statusBadge = QLabel(self.tapeCard)
        self.statusBadge.setObjectName(u"statusBadge")

        self.tapeHeaderRow.addWidget(self.statusBadge)

        self.metricsLabel = QLabel(self.tapeCard)
        self.metricsLabel.setObjectName(u"metricsLabel")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        sizePolicy1.setHorizontalStretch(1)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.metricsLabel.sizePolicy().hasHeightForWidth())
        self.metricsLabel.setSizePolicy(sizePolicy1)
        self.metricsLabel.setProperty(u"muted", True)

        self.tapeHeaderRow.addWidget(self.metricsLabel)

        self.viewLeftBtn = QPushButton(self.tapeCard)
        self.viewLeftBtn.setObjectName(u"viewLeftBtn")
        self.viewLeftBtn.setMinimumSize(QSize(34, 30))
        self.viewLeftBtn.setMaximumSize(QSize(34, 30))

        self.tapeHeaderRow.addWidget(self.viewLeftBtn)

        self.viewCenterBtn = QPushButton(self.tapeCard)
        self.viewCenterBtn.setObjectName(u"viewCenterBtn")

        self.tapeHeaderRow.addWidget(self.viewCenterBtn)

        self.viewRightBtn = QPushButton(self.tapeCard)
        self.viewRightBtn.setObjectName(u"viewRightBtn")
        self.viewRightBtn.setMinimumSize(QSize(34, 30))
        self.viewRightBtn.setMaximumSize(QSize(34, 30))

        self.tapeHeaderRow.addWidget(self.viewRightBtn)


        self.tapeCardLayout.addLayout(self.tapeHeaderRow)

        self.tapeHost = QWidget(self.tapeCard)
        self.tapeHost.setObjectName(u"tapeHost")
        self.tapeHost.setMinimumSize(QSize(0, 142))
        self.tapeHostLayout = QVBoxLayout(self.tapeHost)
        self.tapeHostLayout.setObjectName(u"tapeHostLayout")
        self.tapeHostLayout.setContentsMargins(0, 0, 0, 0)

        self.tapeCardLayout.addWidget(self.tapeHost)

        self.controlsRow = QHBoxLayout()
        self.controlsRow.setSpacing(8)
        self.controlsRow.setObjectName(u"controlsRow")
        self.backBtn = QPushButton(self.tapeCard)
        self.backBtn.setObjectName(u"backBtn")

        self.controlsRow.addWidget(self.backBtn)

        self.stepBtn = QPushButton(self.tapeCard)
        self.stepBtn.setObjectName(u"stepBtn")

        self.controlsRow.addWidget(self.stepBtn)

        self.playBtn = QPushButton(self.tapeCard)
        self.playBtn.setObjectName(u"playBtn")

        self.controlsRow.addWidget(self.playBtn)

        self.runAllBtn = QPushButton(self.tapeCard)
        self.runAllBtn.setObjectName(u"runAllBtn")

        self.controlsRow.addWidget(self.runAllBtn)

        self.resetBtn = QPushButton(self.tapeCard)
        self.resetBtn.setObjectName(u"resetBtn")

        self.controlsRow.addWidget(self.resetBtn)

        self.quickSaveBookmarkBtn = QPushButton(self.tapeCard)
        self.quickSaveBookmarkBtn.setObjectName(u"quickSaveBookmarkBtn")

        self.controlsRow.addWidget(self.quickSaveBookmarkBtn)

        self.controlsSpacer = QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.controlsRow.addItem(self.controlsSpacer)

        self.lblSpeed = QLabel(self.tapeCard)
        self.lblSpeed.setObjectName(u"lblSpeed")
        self.lblSpeed.setProperty(u"muted", True)

        self.controlsRow.addWidget(self.lblSpeed)

        self.speedSlider = QSlider(self.tapeCard)
        self.speedSlider.setObjectName(u"speedSlider")
        self.speedSlider.setMinimumSize(QSize(110, 26))
        self.speedSlider.setMaximumSize(QSize(126, 26))
        self.speedSlider.setMinimum(80)
        self.speedSlider.setMaximum(900)
        self.speedSlider.setValue(280)
        self.speedSlider.setOrientation(Qt.Horizontal)

        self.controlsRow.addWidget(self.speedSlider)

        self.speedValueLabel = QLabel(self.tapeCard)
        self.speedValueLabel.setObjectName(u"speedValueLabel")
        self.speedValueLabel.setMinimumSize(QSize(52, 0))
        self.speedValueLabel.setProperty(u"muted", True)

        self.controlsRow.addWidget(self.speedValueLabel)


        self.tapeCardLayout.addLayout(self.controlsRow)

        self.simFeedbackLabel = QLabel(self.tapeCard)
        self.simFeedbackLabel.setObjectName(u"simFeedbackLabel")

        self.tapeCardLayout.addWidget(self.simFeedbackLabel)


        self.simRootLayout.addWidget(self.tapeCard)

        self.rulesCard = QFrame(self.tabSimulator)
        self.rulesCard.setObjectName(u"rulesCard")
        sizePolicy2 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        sizePolicy2.setHorizontalStretch(0)
        sizePolicy2.setVerticalStretch(1)
        sizePolicy2.setHeightForWidth(self.rulesCard.sizePolicy().hasHeightForWidth())
        self.rulesCard.setSizePolicy(sizePolicy2)
        self.rulesCard.setProperty(u"card", True)
        self.rulesCardLayout = QVBoxLayout(self.rulesCard)
        self.rulesCardLayout.setSpacing(10)
        self.rulesCardLayout.setObjectName(u"rulesCardLayout")
        self.rulesCardLayout.setContentsMargins(16, 14, 16, 14)
        self.rulesHeaderRow = QHBoxLayout()
        self.rulesHeaderRow.setObjectName(u"rulesHeaderRow")
        self.rulesTitle = QLabel(self.rulesCard)
        self.rulesTitle.setObjectName(u"rulesTitle")
        self.rulesTitle.setProperty(u"sectionTitle", True)

        self.rulesHeaderRow.addWidget(self.rulesTitle)

        self.rulesHeaderSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.rulesHeaderRow.addItem(self.rulesHeaderSpacer)

        self.addRuleBtn = QPushButton(self.rulesCard)
        self.addRuleBtn.setObjectName(u"addRuleBtn")

        self.rulesHeaderRow.addWidget(self.addRuleBtn)

        self.delRuleBtn = QPushButton(self.rulesCard)
        self.delRuleBtn.setObjectName(u"delRuleBtn")

        self.rulesHeaderRow.addWidget(self.delRuleBtn)

        self.applyRulesBtn = QPushButton(self.rulesCard)
        self.applyRulesBtn.setObjectName(u"applyRulesBtn")

        self.rulesHeaderRow.addWidget(self.applyRulesBtn)


        self.rulesCardLayout.addLayout(self.rulesHeaderRow)

        self.rulesTable = QTableWidget(self.rulesCard)
        if (self.rulesTable.columnCount() < 6):
            self.rulesTable.setColumnCount(6)
        __qtablewidgetitem = QTableWidgetItem()
        self.rulesTable.setHorizontalHeaderItem(0, __qtablewidgetitem)
        __qtablewidgetitem1 = QTableWidgetItem()
        self.rulesTable.setHorizontalHeaderItem(1, __qtablewidgetitem1)
        __qtablewidgetitem2 = QTableWidgetItem()
        self.rulesTable.setHorizontalHeaderItem(2, __qtablewidgetitem2)
        __qtablewidgetitem3 = QTableWidgetItem()
        self.rulesTable.setHorizontalHeaderItem(3, __qtablewidgetitem3)
        __qtablewidgetitem4 = QTableWidgetItem()
        self.rulesTable.setHorizontalHeaderItem(4, __qtablewidgetitem4)
        __qtablewidgetitem5 = QTableWidgetItem()
        self.rulesTable.setHorizontalHeaderItem(5, __qtablewidgetitem5)
        self.rulesTable.setObjectName(u"rulesTable")
        self.rulesTable.setSelectionBehavior(QAbstractItemView.SelectRows)

        self.rulesCardLayout.addWidget(self.rulesTable)


        self.simRootLayout.addWidget(self.rulesCard)

        self.tabs.addTab(self.tabSimulator, "")
        self.tabTrace = QWidget()
        self.tabTrace.setObjectName(u"tabTrace")
        self.traceRootLayout = QVBoxLayout(self.tabTrace)
        self.traceRootLayout.setSpacing(12)
        self.traceRootLayout.setObjectName(u"traceRootLayout")
        self.traceRootLayout.setContentsMargins(0, 4, 0, 0)
        self.traceCard = QFrame(self.tabTrace)
        self.traceCard.setObjectName(u"traceCard")
        self.traceCard.setProperty(u"card", True)
        self.traceCardLayout = QVBoxLayout(self.traceCard)
        self.traceCardLayout.setSpacing(8)
        self.traceCardLayout.setObjectName(u"traceCardLayout")
        self.traceCardLayout.setContentsMargins(16, 14, 16, 14)
        self.traceHeaderRow = QHBoxLayout()
        self.traceHeaderRow.setObjectName(u"traceHeaderRow")
        self.traceTitle = QLabel(self.traceCard)
        self.traceTitle.setObjectName(u"traceTitle")
        self.traceTitle.setProperty(u"sectionTitle", True)

        self.traceHeaderRow.addWidget(self.traceTitle)

        self.traceHeaderSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.traceHeaderRow.addItem(self.traceHeaderSpacer)

        self.traceCountLabel = QLabel(self.traceCard)
        self.traceCountLabel.setObjectName(u"traceCountLabel")
        self.traceCountLabel.setProperty(u"muted", True)

        self.traceHeaderRow.addWidget(self.traceCountLabel)


        self.traceCardLayout.addLayout(self.traceHeaderRow)

        self.traceTable = QTableWidget(self.traceCard)
        if (self.traceTable.columnCount() < 5):
            self.traceTable.setColumnCount(5)
        __qtablewidgetitem6 = QTableWidgetItem()
        self.traceTable.setHorizontalHeaderItem(0, __qtablewidgetitem6)
        __qtablewidgetitem7 = QTableWidgetItem()
        self.traceTable.setHorizontalHeaderItem(1, __qtablewidgetitem7)
        __qtablewidgetitem8 = QTableWidgetItem()
        self.traceTable.setHorizontalHeaderItem(2, __qtablewidgetitem8)
        __qtablewidgetitem9 = QTableWidgetItem()
        self.traceTable.setHorizontalHeaderItem(3, __qtablewidgetitem9)
        __qtablewidgetitem10 = QTableWidgetItem()
        self.traceTable.setHorizontalHeaderItem(4, __qtablewidgetitem10)
        self.traceTable.setObjectName(u"traceTable")
        self.traceTable.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.traceTable.setSelectionBehavior(QAbstractItemView.SelectRows)

        self.traceCardLayout.addWidget(self.traceTable)


        self.traceRootLayout.addWidget(self.traceCard)

        self.chartCard = QFrame(self.tabTrace)
        self.chartCard.setObjectName(u"chartCard")
        self.chartCard.setProperty(u"card", True)
        self.chartCardLayout = QVBoxLayout(self.chartCard)
        self.chartCardLayout.setSpacing(8)
        self.chartCardLayout.setObjectName(u"chartCardLayout")
        self.chartCardLayout.setContentsMargins(16, 14, 16, 14)
        self.chartHeaderRow = QHBoxLayout()
        self.chartHeaderRow.setObjectName(u"chartHeaderRow")
        self.chartTitle = QLabel(self.chartCard)
        self.chartTitle.setObjectName(u"chartTitle")
        self.chartTitle.setProperty(u"sectionTitle", True)

        self.chartHeaderRow.addWidget(self.chartTitle)

        self.chartHeaderSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.chartHeaderRow.addItem(self.chartHeaderSpacer)

        self.complexityAlgoCombo = QComboBox(self.chartCard)
        self.complexityAlgoCombo.setObjectName(u"complexityAlgoCombo")

        self.chartHeaderRow.addWidget(self.complexityAlgoCombo)

        self.replotBtn = QPushButton(self.chartCard)
        self.replotBtn.setObjectName(u"replotBtn")

        self.chartHeaderRow.addWidget(self.replotBtn)


        self.chartCardLayout.addLayout(self.chartHeaderRow)

        self.chartHost = QWidget(self.chartCard)
        self.chartHost.setObjectName(u"chartHost")
        self.chartHost.setMinimumSize(QSize(0, 220))
        self.chartHostLayout = QVBoxLayout(self.chartHost)
        self.chartHostLayout.setObjectName(u"chartHostLayout")
        self.chartHostLayout.setContentsMargins(0, 0, 0, 0)

        self.chartCardLayout.addWidget(self.chartHost)


        self.traceRootLayout.addWidget(self.chartCard)

        self.tabs.addTab(self.tabTrace, "")
        self.tabDatabase = QWidget()
        self.tabDatabase.setObjectName(u"tabDatabase")
        self.dbRootLayout = QVBoxLayout(self.tabDatabase)
        self.dbRootLayout.setSpacing(12)
        self.dbRootLayout.setObjectName(u"dbRootLayout")
        self.dbRootLayout.setContentsMargins(0, 4, 0, 0)
        self.saveBookmarkCard = QFrame(self.tabDatabase)
        self.saveBookmarkCard.setObjectName(u"saveBookmarkCard")
        self.saveBookmarkCard.setProperty(u"card", True)
        self.saveBookmarkLayout = QVBoxLayout(self.saveBookmarkCard)
        self.saveBookmarkLayout.setSpacing(10)
        self.saveBookmarkLayout.setObjectName(u"saveBookmarkLayout")
        self.saveBookmarkLayout.setContentsMargins(16, 14, 16, 14)
        self.saveBmTitle = QLabel(self.saveBookmarkCard)
        self.saveBmTitle.setObjectName(u"saveBmTitle")
        self.saveBmTitle.setProperty(u"sectionTitle", True)

        self.saveBookmarkLayout.addWidget(self.saveBmTitle)

        self.saveBmFormRow = QHBoxLayout()
        self.saveBmFormRow.setSpacing(10)
        self.saveBmFormRow.setObjectName(u"saveBmFormRow")
        self.bookmarkLabelEdit = QLineEdit(self.saveBookmarkCard)
        self.bookmarkLabelEdit.setObjectName(u"bookmarkLabelEdit")
        sizePolicy.setHeightForWidth(self.bookmarkLabelEdit.sizePolicy().hasHeightForWidth())
        self.bookmarkLabelEdit.setSizePolicy(sizePolicy)

        self.saveBmFormRow.addWidget(self.bookmarkLabelEdit)

        self.bookmarkNotesEdit = QLineEdit(self.saveBookmarkCard)
        self.bookmarkNotesEdit.setObjectName(u"bookmarkNotesEdit")
        sizePolicy.setHeightForWidth(self.bookmarkNotesEdit.sizePolicy().hasHeightForWidth())
        self.bookmarkNotesEdit.setSizePolicy(sizePolicy)

        self.saveBmFormRow.addWidget(self.bookmarkNotesEdit)

        self.saveBookmarkBtn = QPushButton(self.saveBookmarkCard)
        self.saveBookmarkBtn.setObjectName(u"saveBookmarkBtn")

        self.saveBmFormRow.addWidget(self.saveBookmarkBtn)


        self.saveBookmarkLayout.addLayout(self.saveBmFormRow)

        self.dbFeedbackLabel = QLabel(self.saveBookmarkCard)
        self.dbFeedbackLabel.setObjectName(u"dbFeedbackLabel")

        self.saveBookmarkLayout.addWidget(self.dbFeedbackLabel)


        self.dbRootLayout.addWidget(self.saveBookmarkCard)

        self.bookmarksCard = QFrame(self.tabDatabase)
        self.bookmarksCard.setObjectName(u"bookmarksCard")
        self.bookmarksCard.setProperty(u"card", True)
        self.bookmarksCardLayout = QVBoxLayout(self.bookmarksCard)
        self.bookmarksCardLayout.setSpacing(8)
        self.bookmarksCardLayout.setObjectName(u"bookmarksCardLayout")
        self.bookmarksCardLayout.setContentsMargins(16, 14, 16, 14)
        self.bookmarksHeaderRow = QHBoxLayout()
        self.bookmarksHeaderRow.setSpacing(8)
        self.bookmarksHeaderRow.setObjectName(u"bookmarksHeaderRow")
        self.bookmarksTitle = QLabel(self.bookmarksCard)
        self.bookmarksTitle.setObjectName(u"bookmarksTitle")
        self.bookmarksTitle.setProperty(u"sectionTitle", True)

        self.bookmarksHeaderRow.addWidget(self.bookmarksTitle)

        self.bookmarksSpacer = QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.bookmarksHeaderRow.addItem(self.bookmarksSpacer)

        self.bookmarkSearchEdit = QLineEdit(self.bookmarksCard)
        self.bookmarkSearchEdit.setObjectName(u"bookmarkSearchEdit")
        self.bookmarkSearchEdit.setMaximumSize(QSize(180, 16777215))

        self.bookmarksHeaderRow.addWidget(self.bookmarkSearchEdit)

        self.loadBookmarkBtn = QPushButton(self.bookmarksCard)
        self.loadBookmarkBtn.setObjectName(u"loadBookmarkBtn")

        self.bookmarksHeaderRow.addWidget(self.loadBookmarkBtn)

        self.deleteBookmarkBtn = QPushButton(self.bookmarksCard)
        self.deleteBookmarkBtn.setObjectName(u"deleteBookmarkBtn")

        self.bookmarksHeaderRow.addWidget(self.deleteBookmarkBtn)

        self.deleteLastBookmarkBtn = QPushButton(self.bookmarksCard)
        self.deleteLastBookmarkBtn.setObjectName(u"deleteLastBookmarkBtn")

        self.bookmarksHeaderRow.addWidget(self.deleteLastBookmarkBtn)

        self.refreshDbBtn = QPushButton(self.bookmarksCard)
        self.refreshDbBtn.setObjectName(u"refreshDbBtn")

        self.bookmarksHeaderRow.addWidget(self.refreshDbBtn)


        self.bookmarksCardLayout.addLayout(self.bookmarksHeaderRow)

        self.bookmarksTable = QTableWidget(self.bookmarksCard)
        if (self.bookmarksTable.columnCount() < 7):
            self.bookmarksTable.setColumnCount(7)
        __qtablewidgetitem11 = QTableWidgetItem()
        self.bookmarksTable.setHorizontalHeaderItem(0, __qtablewidgetitem11)
        __qtablewidgetitem12 = QTableWidgetItem()
        self.bookmarksTable.setHorizontalHeaderItem(1, __qtablewidgetitem12)
        __qtablewidgetitem13 = QTableWidgetItem()
        self.bookmarksTable.setHorizontalHeaderItem(2, __qtablewidgetitem13)
        __qtablewidgetitem14 = QTableWidgetItem()
        self.bookmarksTable.setHorizontalHeaderItem(3, __qtablewidgetitem14)
        __qtablewidgetitem15 = QTableWidgetItem()
        self.bookmarksTable.setHorizontalHeaderItem(4, __qtablewidgetitem15)
        __qtablewidgetitem16 = QTableWidgetItem()
        self.bookmarksTable.setHorizontalHeaderItem(5, __qtablewidgetitem16)
        __qtablewidgetitem17 = QTableWidgetItem()
        self.bookmarksTable.setHorizontalHeaderItem(6, __qtablewidgetitem17)
        self.bookmarksTable.setObjectName(u"bookmarksTable")
        self.bookmarksTable.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.bookmarksTable.setSelectionBehavior(QAbstractItemView.SelectRows)

        self.bookmarksCardLayout.addWidget(self.bookmarksTable)


        self.dbRootLayout.addWidget(self.bookmarksCard)

        self.activityCard = QFrame(self.tabDatabase)
        self.activityCard.setObjectName(u"activityCard")
        self.activityCard.setProperty(u"card", True)
        self.activityCardLayout = QVBoxLayout(self.activityCard)
        self.activityCardLayout.setSpacing(8)
        self.activityCardLayout.setObjectName(u"activityCardLayout")
        self.activityCardLayout.setContentsMargins(16, 14, 16, 14)
        self.activityTitle = QLabel(self.activityCard)
        self.activityTitle.setObjectName(u"activityTitle")
        self.activityTitle.setProperty(u"sectionTitle", True)

        self.activityCardLayout.addWidget(self.activityTitle)

        self.activityTable = QTableWidget(self.activityCard)
        if (self.activityTable.columnCount() < 4):
            self.activityTable.setColumnCount(4)
        __qtablewidgetitem18 = QTableWidgetItem()
        self.activityTable.setHorizontalHeaderItem(0, __qtablewidgetitem18)
        __qtablewidgetitem19 = QTableWidgetItem()
        self.activityTable.setHorizontalHeaderItem(1, __qtablewidgetitem19)
        __qtablewidgetitem20 = QTableWidgetItem()
        self.activityTable.setHorizontalHeaderItem(2, __qtablewidgetitem20)
        __qtablewidgetitem21 = QTableWidgetItem()
        self.activityTable.setHorizontalHeaderItem(3, __qtablewidgetitem21)
        self.activityTable.setObjectName(u"activityTable")
        self.activityTable.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.activityTable.setSelectionBehavior(QAbstractItemView.SelectRows)

        self.activityCardLayout.addWidget(self.activityTable)


        self.dbRootLayout.addWidget(self.activityCard)

        self.tabs.addTab(self.tabDatabase, "")

        self.bodyLayout.addWidget(self.tabs)


        self.rootLayout.addWidget(self.bodyContainer)

        MainWindow.setCentralWidget(self.centralWidget)
        self.menuBar = QMenuBar(MainWindow)
        self.menuBar.setObjectName(u"menuBar")
        self.menuBar.setGeometry(QRect(0, 0, 1160, 24))
        self.menuFile = QMenu(self.menuBar)
        self.menuFile.setObjectName(u"menuFile")
        self.menuRun = QMenu(self.menuBar)
        self.menuRun.setObjectName(u"menuRun")
        self.menuDatabase = QMenu(self.menuBar)
        self.menuDatabase.setObjectName(u"menuDatabase")
        self.menuHelp = QMenu(self.menuBar)
        self.menuHelp.setObjectName(u"menuHelp")
        MainWindow.setMenuBar(self.menuBar)
        self.statusBar = QStatusBar(MainWindow)
        self.statusBar.setObjectName(u"statusBar")
        MainWindow.setStatusBar(self.statusBar)

        self.menuBar.addAction(self.menuFile.menuAction())
        self.menuBar.addAction(self.menuRun.menuAction())
        self.menuBar.addAction(self.menuDatabase.menuAction())
        self.menuBar.addAction(self.menuHelp.menuAction())
        self.menuFile.addAction(self.actionImportJson)
        self.menuFile.addAction(self.actionExportJson)
        self.menuFile.addSeparator()
        self.menuFile.addAction(self.actionExit)
        self.menuRun.addAction(self.actionStep)
        self.menuRun.addAction(self.actionPlayPause)
        self.menuRun.addAction(self.actionRunAll)
        self.menuRun.addAction(self.actionReset)
        self.menuDatabase.addAction(self.actionSaveBookmark)
        self.menuDatabase.addAction(self.actionDeleteLastBookmark)
        self.menuDatabase.addAction(self.actionRefreshDb)
        self.menuHelp.addAction(self.actionHelp)
        self.menuHelp.addAction(self.actionAbout)

        self.retranslateUi(MainWindow)

        self.tabs.setCurrentIndex(0)


        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"\u0421\u0438\u043c\u0443\u043b\u044f\u0442\u043e\u0440 \u041c\u0430\u0448\u0438\u043d\u044b \u0422\u044c\u044e\u0440\u0438\u043d\u0433\u0430 \u2014 \u041a\u0443\u0440\u0441\u043e\u0432\u0430\u044f \u0440\u0430\u0431\u043e\u0442\u0430", None))
        self.actionImportJson.setText(QCoreApplication.translate("MainWindow", u"\u0418\u043c\u043f\u043e\u0440\u0442\u0438\u0440\u043e\u0432\u0430\u0442\u044c \u043f\u0440\u043e\u0433\u0440\u0430\u043c\u043c\u0443 (.json)...", None))
#if QT_CONFIG(shortcut)
        self.actionImportJson.setShortcut(QCoreApplication.translate("MainWindow", u"Ctrl+O", None))
#endif // QT_CONFIG(shortcut)
        self.actionExportJson.setText(QCoreApplication.translate("MainWindow", u"\u042d\u043a\u0441\u043f\u043e\u0440\u0442\u0438\u0440\u043e\u0432\u0430\u0442\u044c \u043f\u0440\u043e\u0433\u0440\u0430\u043c\u043c\u0443 (.json)...", None))
#if QT_CONFIG(shortcut)
        self.actionExportJson.setShortcut(QCoreApplication.translate("MainWindow", u"Ctrl+S", None))
#endif // QT_CONFIG(shortcut)
        self.actionExit.setText(QCoreApplication.translate("MainWindow", u"\u0412\u044b\u0445\u043e\u0434", None))
#if QT_CONFIG(shortcut)
        self.actionExit.setShortcut(QCoreApplication.translate("MainWindow", u"Ctrl+Q", None))
#endif // QT_CONFIG(shortcut)
        self.actionStep.setText(QCoreApplication.translate("MainWindow", u"\u041e\u0434\u0438\u043d \u0448\u0430\u0433", None))
#if QT_CONFIG(shortcut)
        self.actionStep.setShortcut(QCoreApplication.translate("MainWindow", u"F7", None))
#endif // QT_CONFIG(shortcut)
        self.actionPlayPause.setText(QCoreApplication.translate("MainWindow", u"\u0410\u0432\u0442\u043e\u043f\u0443\u0441\u043a / \u041f\u0430\u0443\u0437\u0430", None))
#if QT_CONFIG(shortcut)
        self.actionPlayPause.setShortcut(QCoreApplication.translate("MainWindow", u"F8", None))
#endif // QT_CONFIG(shortcut)
        self.actionRunAll.setText(QCoreApplication.translate("MainWindow", u"\u0412\u044b\u043f\u043e\u043b\u043d\u0438\u0442\u044c \u0434\u043e \u043a\u043e\u043d\u0446\u0430", None))
#if QT_CONFIG(shortcut)
        self.actionRunAll.setShortcut(QCoreApplication.translate("MainWindow", u"F9", None))
#endif // QT_CONFIG(shortcut)
        self.actionReset.setText(QCoreApplication.translate("MainWindow", u"\u0421\u0431\u0440\u043e\u0441\u0438\u0442\u044c \u043b\u0435\u043d\u0442\u0443", None))
#if QT_CONFIG(shortcut)
        self.actionReset.setShortcut(QCoreApplication.translate("MainWindow", u"Ctrl+R", None))
#endif // QT_CONFIG(shortcut)
        self.actionSaveBookmark.setText(QCoreApplication.translate("MainWindow", u"\u0421\u043e\u0445\u0440\u0430\u043d\u0438\u0442\u044c \u043c\u0435\u0442\u043a\u0443 \u0432 \u0411\u0414", None))
#if QT_CONFIG(shortcut)
        self.actionSaveBookmark.setShortcut(QCoreApplication.translate("MainWindow", u"Ctrl+B", None))
#endif // QT_CONFIG(shortcut)
        self.actionDeleteLastBookmark.setText(QCoreApplication.translate("MainWindow", u"\u0423\u0434\u0430\u043b\u0438\u0442\u044c \u043f\u043e\u0441\u043b\u0435\u0434\u043d\u044e\u044e \u043c\u0435\u0442\u043a\u0443", None))
        self.actionRefreshDb.setText(QCoreApplication.translate("MainWindow", u"\u041e\u0431\u043d\u043e\u0432\u0438\u0442\u044c \u0434\u0430\u043d\u043d\u044b\u0435 \u0438\u0437 \u0411\u0414", None))
#if QT_CONFIG(shortcut)
        self.actionRefreshDb.setShortcut(QCoreApplication.translate("MainWindow", u"F5", None))
#endif // QT_CONFIG(shortcut)
        self.actionHelp.setText(QCoreApplication.translate("MainWindow", u"\u041a\u0440\u0430\u0442\u043a\u0430\u044f \u0441\u043f\u0440\u0430\u0432\u043a\u0430", None))
#if QT_CONFIG(shortcut)
        self.actionHelp.setShortcut(QCoreApplication.translate("MainWindow", u"F1", None))
#endif // QT_CONFIG(shortcut)
        self.actionAbout.setText(QCoreApplication.translate("MainWindow", u"\u041e \u043f\u0440\u043e\u0433\u0440\u0430\u043c\u043c\u0435", None))
        self.brandMark.setText(QCoreApplication.translate("MainWindow", u"\u041c\u0422", None))
        self.appTitle.setText(QCoreApplication.translate("MainWindow", u"\u041c\u0430\u0448\u0438\u043d\u0430 \u0422\u044c\u044e\u0440\u0438\u043d\u0433\u0430", None))
        self.dbStatusLabel.setText(QCoreApplication.translate("MainWindow", u"\u0411\u0414: \u043f\u043e\u0434\u043a\u043b\u044e\u0447\u0435\u043d\u0438\u0435...", None))
        self.lblAlgo.setText(QCoreApplication.translate("MainWindow", u"\u0410\u043b\u0433\u043e\u0440\u0438\u0442\u043c:", None))
#if QT_CONFIG(tooltip)
        self.algoInfoBtn.setToolTip(QCoreApplication.translate("MainWindow", u"\u041f\u043e\u044f\u0441\u043d\u0435\u043d\u0438\u0435 \u0438 \u043e\u0446\u0435\u043d\u043a\u0430 \u0441\u043b\u043e\u0436\u043d\u043e\u0441\u0442\u0438 \u0430\u043b\u0433\u043e\u0440\u0438\u0442\u043c\u0430", None))
#endif // QT_CONFIG(tooltip)
        self.algoInfoBtn.setText(QCoreApplication.translate("MainWindow", u"?", None))
        self.lblInput.setText(QCoreApplication.translate("MainWindow", u"\u0412\u0445\u043e\u0434\u043d\u043e\u0435 \u0441\u043b\u043e\u0432\u043e:", None))
        self.inputEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"\u0412\u0432\u0435\u0434\u0438\u0442\u0435 \u0441\u0442\u0440\u043e\u043a\u0443 \u0441\u0438\u043c\u0432\u043e\u043b\u043e\u0432 \u0438\u043b\u0438 \u0432\u044b\u0431\u0435\u0440\u0438\u0442\u0435 \u043f\u0440\u0438\u043c\u0435\u0440", None))
        self.loadBtn.setText(QCoreApplication.translate("MainWindow", u"\u0417\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u044c \u043d\u0430 \u043b\u0435\u043d\u0442\u0443", None))
        self.loadBtn.setProperty(u"variant", QCoreApplication.translate("MainWindow", u"primary", None))
        self.tapeTitle.setText(QCoreApplication.translate("MainWindow", u"\u041b\u0435\u043d\u0442\u0430 \u041c\u0430\u0448\u0438\u043d\u044b \u0422\u044c\u044e\u0440\u0438\u043d\u0433\u0430", None))
        self.statusBadge.setText(QCoreApplication.translate("MainWindow", u"\u0413\u043e\u0442\u043e\u0432\u0430 \u043a \u0437\u0430\u043f\u0443\u0441\u043a\u0443", None))
        self.statusBadge.setProperty(u"badge", QCoreApplication.translate("MainWindow", u"state", None))
        self.metricsLabel.setText(QCoreApplication.translate("MainWindow", u"\u0428\u0430\u0433: 0 \u2022 \u0413\u043e\u043b\u043e\u0432\u043a\u0430: 0 \u2022 \u0421\u043e\u0441\u0442\u043e\u044f\u043d\u0438\u0435: q0", None))
#if QT_CONFIG(tooltip)
        self.viewLeftBtn.setToolTip(QCoreApplication.translate("MainWindow", u"\u0421\u0434\u0432\u0438\u043d\u0443\u0442\u044c \u043f\u0440\u043e\u0441\u043c\u043e\u0442\u0440 \u043b\u0435\u043d\u0442\u044b \u0432\u043b\u0435\u0432\u043e", None))
#endif // QT_CONFIG(tooltip)
        self.viewLeftBtn.setText("")
        self.viewCenterBtn.setText(QCoreApplication.translate("MainWindow", u"\u041a \u0433\u043e\u043b\u043e\u0432\u043a\u0435", None))
#if QT_CONFIG(tooltip)
        self.viewRightBtn.setToolTip(QCoreApplication.translate("MainWindow", u"\u0421\u0434\u0432\u0438\u043d\u0443\u0442\u044c \u043f\u0440\u043e\u0441\u043c\u043e\u0442\u0440 \u043b\u0435\u043d\u0442\u044b \u0432\u043f\u0440\u0430\u0432\u043e", None))
#endif // QT_CONFIG(tooltip)
        self.viewRightBtn.setText("")
        self.backBtn.setText(QCoreApplication.translate("MainWindow", u"\u2190 \u041d\u0430\u0437\u0430\u0434", None))
        self.stepBtn.setText(QCoreApplication.translate("MainWindow", u"\u0412\u043f\u0435\u0440\u0451\u0434 \u2192", None))
        self.stepBtn.setProperty(u"variant", QCoreApplication.translate("MainWindow", u"primary", None))
        self.playBtn.setText(QCoreApplication.translate("MainWindow", u"\u25b6 \u0410\u0432\u0442\u043e\u043f\u0443\u0441\u043a", None))
        self.playBtn.setProperty(u"variant", QCoreApplication.translate("MainWindow", u"success", None))
        self.runAllBtn.setText(QCoreApplication.translate("MainWindow", u"\u0412\u044b\u043f\u043e\u043b\u043d\u0438\u0442\u044c \u0434\u043e \u043a\u043e\u043d\u0446\u0430", None))
        self.resetBtn.setText(QCoreApplication.translate("MainWindow", u"\u0421\u0431\u0440\u043e\u0441", None))
        self.resetBtn.setProperty(u"variant", QCoreApplication.translate("MainWindow", u"danger-solid", None))
        self.quickSaveBookmarkBtn.setText(QCoreApplication.translate("MainWindow", u"\u0421\u043e\u0445\u0440\u0430\u043d\u0438\u0442\u044c \u043c\u0435\u0442\u043a\u0443", None))
        self.lblSpeed.setText(QCoreApplication.translate("MainWindow", u"\u0418\u043d\u0442\u0435\u0440\u0432\u0430\u043b:", None))
        self.speedValueLabel.setText(QCoreApplication.translate("MainWindow", u"280 \u043c\u0441", None))
        self.simFeedbackLabel.setText("")
        self.simFeedbackLabel.setProperty(u"feedback", QCoreApplication.translate("MainWindow", u"success", None))
        self.rulesTitle.setText(QCoreApplication.translate("MainWindow", u"\u0422\u0430\u0431\u043b\u0438\u0446\u0430 \u043f\u0435\u0440\u0435\u0445\u043e\u0434\u043e\u0432 \u03b4(q, s) \u2192 (q', s', D)", None))
        self.addRuleBtn.setText(QCoreApplication.translate("MainWindow", u"+ \u0414\u043e\u0431\u0430\u0432\u0438\u0442\u044c \u043f\u0440\u0430\u0432\u0438\u043b\u043e", None))
        self.delRuleBtn.setText(QCoreApplication.translate("MainWindow", u"\u0423\u0434\u0430\u043b\u0438\u0442\u044c \u0441\u0442\u0440\u043e\u043a\u0443", None))
        self.delRuleBtn.setProperty(u"variant", QCoreApplication.translate("MainWindow", u"danger", None))
        self.applyRulesBtn.setText(QCoreApplication.translate("MainWindow", u"\u041f\u0440\u0438\u043c\u0435\u043d\u0438\u0442\u044c \u0442\u0430\u0431\u043b\u0438\u0446\u0443", None))
        self.applyRulesBtn.setProperty(u"variant", QCoreApplication.translate("MainWindow", u"primary", None))
        ___qtablewidgetitem = self.rulesTable.horizontalHeaderItem(0)
        ___qtablewidgetitem.setText(QCoreApplication.translate("MainWindow", u"\u0421\u043e\u0441\u0442\u043e\u044f\u043d\u0438\u0435 q", None))
        ___qtablewidgetitem1 = self.rulesTable.horizontalHeaderItem(1)
        ___qtablewidgetitem1.setText(QCoreApplication.translate("MainWindow", u"\u0427\u0438\u0442\u0430\u0435\u043c s", None))
        ___qtablewidgetitem2 = self.rulesTable.horizontalHeaderItem(2)
        ___qtablewidgetitem2.setText(QCoreApplication.translate("MainWindow", u"\u041d\u043e\u0432\u043e\u0435 \u0441\u043e\u0441\u0442. q'", None))
        ___qtablewidgetitem3 = self.rulesTable.horizontalHeaderItem(3)
        ___qtablewidgetitem3.setText(QCoreApplication.translate("MainWindow", u"\u041f\u0438\u0448\u0435\u043c s'", None))
        ___qtablewidgetitem4 = self.rulesTable.horizontalHeaderItem(4)
        ___qtablewidgetitem4.setText(QCoreApplication.translate("MainWindow", u"\u0421\u0434\u0432\u0438\u0433 D", None))
        ___qtablewidgetitem5 = self.rulesTable.horizontalHeaderItem(5)
        ___qtablewidgetitem5.setText(QCoreApplication.translate("MainWindow", u"\u041f\u043e\u044f\u0441\u043d\u0435\u043d\u0438\u0435", None))
        self.tabs.setTabText(self.tabs.indexOf(self.tabSimulator), QCoreApplication.translate("MainWindow", u"\u0421\u0438\u043c\u0443\u043b\u044f\u0442\u043e\u0440 \u0438 \u043f\u0440\u0430\u0432\u0438\u043b\u0430", None))
        self.traceTitle.setText(QCoreApplication.translate("MainWindow", u"\u0416\u0443\u0440\u043d\u0430\u043b \u0442\u0440\u0430\u0441\u0441\u0438\u0440\u043e\u0432\u043a\u0438 \u043a\u043e\u043d\u0444\u0438\u0433\u0443\u0440\u0430\u0446\u0438\u0438", None))
        self.traceCountLabel.setText(QCoreApplication.translate("MainWindow", u"\u0412\u044b\u043f\u043e\u043b\u043d\u0435\u043d\u043e \u0448\u0430\u0433\u043e\u0432: 0", None))
        ___qtablewidgetitem6 = self.traceTable.horizontalHeaderItem(0)
        ___qtablewidgetitem6.setText(QCoreApplication.translate("MainWindow", u"\u0428\u0430\u0433", None))
        ___qtablewidgetitem7 = self.traceTable.horizontalHeaderItem(1)
        ___qtablewidgetitem7.setText(QCoreApplication.translate("MainWindow", u"\u041f\u0440\u0430\u0432\u0438\u043b\u043e \u043f\u0435\u0440\u0435\u0445\u043e\u0434\u0430", None))
        ___qtablewidgetitem8 = self.traceTable.horizontalHeaderItem(2)
        ___qtablewidgetitem8.setText(QCoreApplication.translate("MainWindow", u"\u0413\u043e\u043b\u043e\u0432\u043a\u0430", None))
        ___qtablewidgetitem9 = self.traceTable.horizontalHeaderItem(3)
        ___qtablewidgetitem9.setText(QCoreApplication.translate("MainWindow", u"\u0421\u0434\u0432\u0438\u0433", None))
        ___qtablewidgetitem10 = self.traceTable.horizontalHeaderItem(4)
        ___qtablewidgetitem10.setText(QCoreApplication.translate("MainWindow", u"\u0421\u043e\u0434\u0435\u0440\u0436\u0438\u043c\u043e\u0435 \u043b\u0435\u043d\u0442\u044b", None))
        self.chartTitle.setText(QCoreApplication.translate("MainWindow", u"\u042d\u043a\u0441\u043f\u0435\u0440\u0438\u043c\u0435\u043d\u0442\u0430\u043b\u044c\u043d\u0430\u044f \u043e\u0446\u0435\u043d\u043a\u0430 \u0442\u0440\u0443\u0434\u043e\u0451\u043c\u043a\u043e\u0441\u0442\u0438 T(n)", None))
        self.replotBtn.setText(QCoreApplication.translate("MainWindow", u"\u041f\u0435\u0440\u0435\u0441\u0447\u0438\u0442\u0430\u0442\u044c \u0433\u0440\u0430\u0444\u0438\u043a", None))
        self.tabs.setTabText(self.tabs.indexOf(self.tabTrace), QCoreApplication.translate("MainWindow", u"\u0422\u0440\u0430\u0441\u0441\u0438\u0440\u043e\u0432\u043a\u0430 \u0438 \u0441\u043b\u043e\u0436\u043d\u043e\u0441\u0442\u044c", None))
        self.saveBmTitle.setText(QCoreApplication.translate("MainWindow", u"\u0421\u043e\u0445\u0440\u0430\u043d\u0435\u043d\u0438\u0435 \u043c\u0435\u0442\u043a\u0438 \u0442\u0435\u043a\u0443\u0449\u0435\u0433\u043e \u0441\u043e\u0441\u0442\u043e\u044f\u043d\u0438\u044f \u0432 \u0431\u0430\u0437\u0443 \u0434\u0430\u043d\u043d\u044b\u0445", None))
        self.bookmarkLabelEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"\u041d\u0430\u0437\u0432\u0430\u043d\u0438\u0435 \u043c\u0435\u0442\u043a\u0438 (\u043d\u0430\u043f\u0440\u0438\u043c\u0435\u0440: \u0422\u0435\u0441\u0442 \u043f\u0430\u043b\u0438\u043d\u0434\u0440\u043e\u043c\u0430 10101)", None))
        self.bookmarkNotesEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"\u041a\u043e\u043c\u043c\u0435\u043d\u0442\u0430\u0440\u0438\u0439 (\u043d\u0435\u043e\u0431\u044f\u0437\u0430\u0442\u0435\u043b\u044c\u043d\u043e)", None))
        self.saveBookmarkBtn.setText(QCoreApplication.translate("MainWindow", u"\u0421\u043e\u0445\u0440\u0430\u043d\u0438\u0442\u044c \u043c\u0435\u0442\u043a\u0443", None))
        self.saveBookmarkBtn.setProperty(u"variant", QCoreApplication.translate("MainWindow", u"primary", None))
        self.dbFeedbackLabel.setText("")
        self.dbFeedbackLabel.setProperty(u"feedback", QCoreApplication.translate("MainWindow", u"success", None))
        self.bookmarksTitle.setText(QCoreApplication.translate("MainWindow", u"\u0421\u043e\u0445\u0440\u0430\u043d\u0451\u043d\u043d\u044b\u0435 \u043c\u0435\u0442\u043a\u0438", None))
        self.bookmarkSearchEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"\u041f\u043e\u0438\u0441\u043a \u043c\u0435\u0442\u043a\u0438...", None))
        self.loadBookmarkBtn.setText(QCoreApplication.translate("MainWindow", u"\u0417\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u044c \u043d\u0430 \u043b\u0435\u043d\u0442\u0443", None))
        self.loadBookmarkBtn.setProperty(u"variant", QCoreApplication.translate("MainWindow", u"primary", None))
        self.deleteBookmarkBtn.setText(QCoreApplication.translate("MainWindow", u"\u0423\u0434\u0430\u043b\u0438\u0442\u044c", None))
        self.deleteBookmarkBtn.setProperty(u"variant", QCoreApplication.translate("MainWindow", u"danger", None))
        self.deleteLastBookmarkBtn.setText(QCoreApplication.translate("MainWindow", u"\u0423\u0434\u0430\u043b\u0438\u0442\u044c \u043f\u043e\u0441\u043b\u0435\u0434\u043d\u044e\u044e", None))
        self.deleteLastBookmarkBtn.setProperty(u"variant", QCoreApplication.translate("MainWindow", u"danger", None))
        self.refreshDbBtn.setText(QCoreApplication.translate("MainWindow", u"\u041e\u0431\u043d\u043e\u0432\u0438\u0442\u044c", None))
        ___qtablewidgetitem11 = self.bookmarksTable.horizontalHeaderItem(0)
        ___qtablewidgetitem11.setText(QCoreApplication.translate("MainWindow", u"ID", None))
        ___qtablewidgetitem12 = self.bookmarksTable.horizontalHeaderItem(1)
        ___qtablewidgetitem12.setText(QCoreApplication.translate("MainWindow", u"\u041c\u0435\u0442\u043a\u0430", None))
        ___qtablewidgetitem13 = self.bookmarksTable.horizontalHeaderItem(2)
        ___qtablewidgetitem13.setText(QCoreApplication.translate("MainWindow", u"\u0410\u043b\u0433\u043e\u0440\u0438\u0442\u043c", None))
        ___qtablewidgetitem14 = self.bookmarksTable.horizontalHeaderItem(3)
        ___qtablewidgetitem14.setText(QCoreApplication.translate("MainWindow", u"\u0412\u0445\u043e\u0434 \u2192 \u0418\u0442\u043e\u0433", None))
        ___qtablewidgetitem15 = self.bookmarksTable.horizontalHeaderItem(4)
        ___qtablewidgetitem15.setText(QCoreApplication.translate("MainWindow", u"\u0428\u0430\u0433\u0438", None))
        ___qtablewidgetitem16 = self.bookmarksTable.horizontalHeaderItem(5)
        ___qtablewidgetitem16.setText(QCoreApplication.translate("MainWindow", u"\u041a\u043e\u043c\u043c\u0435\u043d\u0442\u0430\u0440\u0438\u0439", None))
        ___qtablewidgetitem17 = self.bookmarksTable.horizontalHeaderItem(6)
        ___qtablewidgetitem17.setText(QCoreApplication.translate("MainWindow", u"\u0421\u043e\u0445\u0440\u0430\u043d\u0435\u043d\u043e", None))
        self.activityTitle.setText(QCoreApplication.translate("MainWindow", u"\u0416\u0443\u0440\u043d\u0430\u043b \u043b\u043e\u0433\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u044f \u0434\u0435\u0439\u0441\u0442\u0432\u0438\u0439", None))
        ___qtablewidgetitem18 = self.activityTable.horizontalHeaderItem(0)
        ___qtablewidgetitem18.setText(QCoreApplication.translate("MainWindow", u"ID", None))
        ___qtablewidgetitem19 = self.activityTable.horizontalHeaderItem(1)
        ___qtablewidgetitem19.setText(QCoreApplication.translate("MainWindow", u"\u0421\u043e\u0431\u044b\u0442\u0438\u0435", None))
        ___qtablewidgetitem20 = self.activityTable.horizontalHeaderItem(2)
        ___qtablewidgetitem20.setText(QCoreApplication.translate("MainWindow", u"\u0412\u0440\u0435\u043c\u044f", None))
        ___qtablewidgetitem21 = self.activityTable.horizontalHeaderItem(3)
        ___qtablewidgetitem21.setText(QCoreApplication.translate("MainWindow", u"\u041f\u043e\u0434\u0440\u043e\u0431\u043d\u043e\u0441\u0442\u0438", None))
        self.tabs.setTabText(self.tabs.indexOf(self.tabDatabase), QCoreApplication.translate("MainWindow", u"\u041c\u0435\u0442\u043a\u0438 \u0438 \u0436\u0443\u0440\u043d\u0430\u043b (\u0411\u0414)", None))
        self.menuFile.setTitle(QCoreApplication.translate("MainWindow", u"\u0424\u0430\u0439\u043b", None))
        self.menuRun.setTitle(QCoreApplication.translate("MainWindow", u"\u0412\u044b\u043f\u043e\u043b\u043d\u0435\u043d\u0438\u0435", None))
        self.menuDatabase.setTitle(QCoreApplication.translate("MainWindow", u"\u0411\u0430\u0437\u0430 \u0434\u0430\u043d\u043d\u044b\u0445", None))
        self.menuHelp.setTitle(QCoreApplication.translate("MainWindow", u"\u0421\u043f\u0440\u0430\u0432\u043a\u0430", None))
    # retranslateUi

