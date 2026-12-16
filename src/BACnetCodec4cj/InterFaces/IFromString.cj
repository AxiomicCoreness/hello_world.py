// SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas (MrTeanotCoffee) <mrteanotcoffee@gmail.com>
// SPDX-License-Identifier: LicenseRef-Clarke-Yoursa-Tee

package BACnetCodec4cj.InterFaces

public interface IFromString<T> {
    static func fromString(arg: String): T
}
