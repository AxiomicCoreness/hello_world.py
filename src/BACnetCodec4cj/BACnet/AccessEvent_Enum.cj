// SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas (MrTeanotCoffee) <mrteanotcoffee@gmail.com>
// SPDX-License-Identifier: LicenseRef-Clarke-Yoursa-Tee

package BACnetCodec4cj.BACnet

import BACnetCodec4cj.InterFaces.IFromString
import BACnetCodec4cj.InterFaces.IFromUInt32
import BACnetCodec4cj.InterFaces.IToUInt32
import BACnetCodec4cj.DecodeException.DecodeException
import BACnetCodec4cj.EncodeException.EncodeException

// Skeleton only — full AccessEvent enum body (variants + codec methods)
// is not in this commit. Replace this placeholder with the complete
// AccessEvent_Enum implementation when bridging the remaining 402 lines.

public enum AccessEvent <: IToUInt32 {
    | None
    | Granted
    | Denied

    public func toUInt32(): UInt32 {
        match (this) {
            case None => 0
            case Granted => 1
            case Denied => 2
        }
    }

    public static func fromUInt32(arg: UInt32): AccessEvent {
        match (arg) {
            case 0 => None
            case 1 => Granted
            case 2 => Denied
            case _ => throw DecodeException("AccessEvent: unknown code ${arg}")
        }
    }

    public static func fromString(arg: String): AccessEvent {
        let s = arg
        match (s) {
            case "none" | "None" => None
            case "granted" | "Granted" => Granted
            case "denied" | "Denied" => Denied
            case _ => throw DecodeException("AccessEvent: unknown name ${arg}")
        }
    }
}
