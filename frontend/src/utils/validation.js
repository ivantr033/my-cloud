const USERNAME_REGEX = /^[A-Za-z][A-Za-z0-9]{3,19}$/;
const EMAIL_REGEX = /^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/;

export function validateUsername(value) {
    if (!value) {
        return 'Введите логин.';
    }
    if (!USERNAME_REGEX.test(value)) {
        return 'Логин должен содержать от 4 до 20 символов, начинаться с латинской буквы и состоять только из латинских букв и цифр.';
    }
    return '';
}

export function validateFullName(value) {
    const trimmed = value.trim();
    if (!trimmed) {
        return 'Введите полное имя.';
    }
    if (trimmed.length > 150) {
        return 'Полное имя не должно превышать 150 символов.';
    }
    return '';
}

export function validateEmail(value) {
    const trimmed = value.trim();
    if (!trimmed) {
        return 'Введите email.';
    }
    if (!EMAIL_REGEX.test(trimmed)) {
        return 'Введите корректный адрес электронной почты.';
    }
    return '';
}

export function validatePassword(value) {
    if (!value) {
        return 'Введите пароль.';
    }
    if (value.length < 6) {
        return 'Пароль должен содержать не менее 6 символов.';
    }
    if (!/[A-Z]/.test(value)) {
        return 'Пароль должен содержать хотя бы одну заглавную латинскую букву.';
    }
    if (!/\d/.test(value)) {
        return 'Пароль должен содержать хотя бы одну цифру.';
    }
    if (!/[^A-Za-z0-9\s]/.test(value)) {
        return 'Пароль должен содержать хотя бы один специальный символ.';
    }
    return '';
}

export function validateRegistrationForm(values) {
    const errors = {};

    const usernameError = validateUsername(values.username);
    if (usernameError) errors.username = usernameError;

    const fullNameError = validateFullName(values.full_name);
    if (fullNameError) errors.full_name = fullNameError;

    const emailError = validateEmail(values.email);
    if (emailError) errors.email = emailError;

    const passwordError = validatePassword(values.password);
    if (passwordError) errors.password = passwordError;

    return errors;
}
