// SPDX-License-Identifier: GPL-2.0-or-later
#include <KPluginFactory>

#include <QDir>
#include <QFileInfo>
#include <QJsonArray>
#include <QJsonObject>
#include <QProcess>
#include <QProcessEnvironment>
#include <QStandardPaths>
#include <QUrl>

#include <purpose/pluginbase.h>

namespace
{
struct LaunchTarget {
    QString program;
    QStringList prefixArgs;
    bool forceX11Backend = false;
};

LaunchTarget resolveLocalSendTarget()
{
    // 1. Highest priority: user's explicit wrapper from localsend-purpose-kde README.
    const QString userWrapper = QDir::home().filePath(QStringLiteral(".local/bin/localsend_app"));
    if (QFileInfo(userWrapper).isExecutable()) {
        return {userWrapper, {}, false};
    }

    // 2. Standard executables on PATH or common package install locations.
    const QStringList candidates = {
        QStandardPaths::findExecutable(QStringLiteral("localsend_app")),
        QStandardPaths::findExecutable(QStringLiteral("localsend")),
        QStringLiteral("/opt/localsend_app/localsend_app"),
        QStringLiteral("/usr/bin/localsend_app"),
        QStringLiteral("/usr/bin/localsend"),
    };
    for (const QString &candidate : candidates) {
        if (!candidate.isEmpty() && QFileInfo(candidate).isExecutable()) {
            const bool isOptDeb = candidate.startsWith(QStringLiteral("/opt/localsend_app/"));
            return {candidate, {}, isOptDeb};
        }
    }

    // 3. Flatpak installation fallback (org.localsend.localsend_app).
    const QString flatpak = QStandardPaths::findExecutable(QStringLiteral("flatpak"));
    if (!flatpak.isEmpty()) {
        const QString userFp = QDir::home().filePath(
            QStringLiteral(".local/share/flatpak/app/org.localsend.localsend_app"));
        const QString sysFp = QStringLiteral("/var/lib/flatpak/app/org.localsend.localsend_app");
        if (QFileInfo::exists(userFp) || QFileInfo::exists(sysFp)) {
            return {flatpak, {QStringLiteral("run"), QStringLiteral("org.localsend.localsend_app")}, false};
        }
    }

    return {};
}
} // namespace

class LocalSendJob : public Purpose::Job
{
    Q_OBJECT

public:
    explicit LocalSendJob(QObject *parent = nullptr)
        : Purpose::Job(parent)
    {
    }

    void start() override
    {
        const QJsonArray urls = data().value(QStringLiteral("urls")).toArray();

        if (urls.isEmpty()) {
            fail(QStringLiteral("No files were selected."));
            return;
        }

        QStringList paths;
        paths.reserve(urls.size());

        for (const QJsonValue &value : urls) {
            const QUrl url(value.toString());

            if (!url.isLocalFile()) {
                fail(QStringLiteral("LocalSend can only send local files."));
                return;
            }

            const QString path = url.toLocalFile();

            if (!QFileInfo::exists(path)) {
                fail(QStringLiteral("Selected file does not exist: ") + path);
                return;
            }

            paths.append(path);
        }

        const LaunchTarget target = resolveLocalSendTarget();
        if (target.program.isEmpty()) {
            fail(QStringLiteral("LocalSend executable or ~/.local/bin/localsend_app wrapper was not found."));
            return;
        }

        QProcess proc;
        proc.setProgram(target.program);
        proc.setArguments(target.prefixArgs + paths);
        proc.setWorkingDirectory(QDir::homePath());

        if (target.forceX11Backend && qEnvironmentVariableIsSet("WAYLAND_DISPLAY")
            && !qEnvironmentVariableIsSet("GDK_BACKEND")) {
            QProcessEnvironment env = QProcessEnvironment::systemEnvironment();
            env.insert(QStringLiteral("GDK_BACKEND"), QStringLiteral("x11"));
            proc.setProcessEnvironment(env);
        }

        // Launch detached so Dolphin never blocks waiting for LocalSend transfers.
        qint64 pid = 0;
        if (!proc.startDetached(&pid)) {
            fail(QStringLiteral("Could not start LocalSend."));
            return;
        }

        emitResult();
    }

private:
    void fail(const QString &message)
    {
        setError(1);
        setErrorText(message);
        emitResult();
    }
};

class LocalSendPlugin : public Purpose::PluginBase
{
    Q_OBJECT

public:
    using PluginBase::PluginBase;

    Purpose::Job *createJob() const override
    {
        return new LocalSendJob();
    }
};

K_PLUGIN_CLASS_WITH_JSON(
    LocalSendPlugin,
    "localsendplugin.json"
)

#include "localsendpurpose.moc"
