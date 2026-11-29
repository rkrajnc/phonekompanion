/*
 * SPDX-FileCopyrightText: 2026 Rok Krajnc <rok.krajnc@gmail.com>
 *
 * SPDX-License-Identifier: GPL-2.0-only OR GPL-3.0-only OR LicenseRef-KDE-Accepted-GPL
 */

#pragma once

#include <QDateTime>
#include <QHash>
#include <QObject>
#include <QStringList>

class QProcess;

/**
 * adb and scrcpy on this computer, and the adb devices connected to it; shared by all phones
 */
class Adb : public QObject
{
    Q_OBJECT

public:
    explicit Adb(QObject *parent = nullptr);
    ~Adb() override;

    /**
     * Looks for the tools again, as they may have been installed in the meantime
     */
    void findTools();

    QString adb() const;
    QString scrcpy() const;
    /**
     * Also "scrcpy-server" when the one found is of another version than scrcpy
     */
    QStringList missingTools() const;
    /**
     * The version of scrcpy, when the scrcpy-server found does not match it, else empty
     */
    QString mismatchedScrcpyVersion() const;
    /**
     * Serials of the connected devices
     */
    QStringList devices() const;
    /**
     * The IP address of a device, from its serial or its mDNS service
     */
    QString deviceAddress(const QString &serial) const;

Q_SIGNALS:
    void toolsChanged();
    /**
     * The devices or their mDNS addresses changed
     */
    void devicesChanged();

private:
    void trackDevices();
    void stopTracking();
    void readTrackedDevices();
    void refreshMdnsServices();
    // The version scrcpy reports, or empty; read again only when the program changed
    QString scrcpyVersion();
    // Whether the scrcpy-server at the path is of the version; true when that cannot be told
    bool serverMatches(const QString &path, const QString &version);

    QString m_adb;
    QString m_scrcpy;
    QStringList m_missingTools;
    QString m_mismatchedScrcpyVersion;
    // The last version read, of scrcpy as it was then
    QString m_scrcpyVersion;
    QString m_scrcpyVersionOf;
    QDateTime m_scrcpyVersionTime;
    // The last server checked, as it was then, and the version it was checked for
    QString m_checkedServer;
    QDateTime m_checkedServerTime;
    QString m_checkedServerVersion;
    bool m_checkedServerMatches = true;
    // adb track-devices, reports every change of the connected devices
    QProcess *m_tracker = nullptr;
    QByteArray m_trackerOutput;
    QStringList m_devices;
    // mDNS service name -> IP address, for the adb-tls-connect services
    QHash<QString, QString> m_mdnsAddresses;
};
