import MyButton from "./UI/button/MyButton";

const completingAppointment = ({closeFunction}) => {

    return(
        <div>
            <MyButton onClick={() => closeFunction()} className="d-flex justify-content-center mybtn-active">Закрыть</MyButton>
        </div>
    )
}
export default completingAppointment