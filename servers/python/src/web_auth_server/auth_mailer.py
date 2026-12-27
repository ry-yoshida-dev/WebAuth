"""Writing and sending of the emails, in each language."""

from dataclasses import dataclass

from .email_sender import EmailSender
from .locale import Locale


@dataclass(frozen=True)
class AuthMailer:
    """Writes the emails in the user's language and sends them.

    Parameters
    ----------
    sender : EmailSender
        How the emails are sent.
    app_name : str
        Name of the application, written in the emails.
    """

    sender: EmailSender
    app_name: str

    def send_code(self, recipient: str, code: str, minutes: int, locale: Locale) -> None:
        """Send the code confirming an email address.

        Parameters
        ----------
        recipient : str
            Address to confirm.
        code : str
            The code.
        minutes : int
            Minutes the code works for.
        locale : Locale
            Language to write in.
        """
        match locale:
            case Locale.JAPANESE:
                subject: str = f"{self.app_name} の確認コード: {code}"
                body: str = (
                    f"確認コード: {code}\n\n{minutes}分以内に画面に入力してください。\n"
                    + "心当たりがない場合は、このメールを無視してください。コードは誰にも教えないでください。"
                )
            case Locale.ENGLISH:
                subject = f"Your {self.app_name} code: {code}"
                body = (
                    f"Your code: {code}\n\nEnter it on the page within {minutes} minutes.\n"
                    + "If you did not ask for it, ignore this email. Never share the code with anyone."
                )
        self.sender.send(recipient, subject, body)

    def send_already_registered(self, recipient: str, app_url: str, locale: Locale) -> None:
        """Tell the owner of a registered address that someone tried to sign up with it.

        Parameters
        ----------
        recipient : str
            The registered address.
        app_url : str
            Address of the sign-in page.
        locale : Locale
            Language to write in.
        """
        match locale:
            case Locale.JAPANESE:
                subject: str = f"{self.app_name} のアカウントは登録済みです"
                body: str = (
                    f"このメールアドレスは登録済みです。ログインするか、パスワードを再設定してください。\n{app_url}\n\n"
                    + "心当たりがない場合は、このメールを無視してください。"
                )
            case Locale.ENGLISH:
                subject = f"You already have a {self.app_name} account"
                body = (
                    f"This email address is already registered. Sign in, or reset your password.\n{app_url}\n\n"
                    + "If you did not try to sign up, ignore this email."
                )
        self.sender.send(recipient, subject, body)

    def send_reset_link(self, recipient: str, link: str, minutes: int, locale: Locale) -> None:
        """Send the link for choosing a new password.

        Parameters
        ----------
        recipient : str
            Address of the account.
        link : str
            The link.
        minutes : int
            Minutes the link works for.
        locale : Locale
            Language to write in.
        """
        match locale:
            case Locale.JAPANESE:
                subject: str = f"{self.app_name} のパスワード再設定"
                body: str = (
                    f"{minutes}分以内に次のリンクを開き、新しいパスワードを設定してください。\n{link}\n\n"
                    + "心当たりがない場合は、このメールを無視してください。パスワードは変わりません。"
                )
            case Locale.ENGLISH:
                subject = f"Reset your {self.app_name} password"
                body = (
                    f"Open this link within {minutes} minutes to choose a new password.\n{link}\n\n"
                    + "If you did not ask for it, ignore this email. Your password stays the same."
                )
        self.sender.send(recipient, subject, body)
