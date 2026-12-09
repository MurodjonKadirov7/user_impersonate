import { Component } from "@odoo/owl";
import { browser } from "@web/core/browser/browser";
import { rpc } from "@web/core/network/rpc";
import { registry } from "@web/core/registry";
import { user } from "@web/core/user";
import { session } from "@web/session";

export class ImpersonationBadge extends Component {
    static template = "user_impersonate.ImpersonationBadge";
    static props = {};

    setup() {
        this.impersonator = session.impersonator;
        this.userName = user.name;
    }

    async onBack() {
        const result = await rpc("/web/impersonate/stop");
        browser.location.href = (result && result.url) || "/odoo";
    }
}

if (session.impersonator) {
    registry
        .category("systray")
        .add("user_impersonate.ImpersonationBadge", { Component: ImpersonationBadge }, { sequence: 1 });
}
